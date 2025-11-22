from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlmodel import Session, select
from typing import List, Annotated, Optional
from pydantic import BaseModel
import httpx
import os
from jose import JWTError, jwt
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests

from database import create_db_and_tables, get_session
from models import User, Project, Deployment, Domain
from auth import get_password_hash, verify_password, create_access_token, SECRET_KEY, ALGORITHM
from ai_service import analyze_code_and_get_plan

app = FastAPI()

# Auth Schemas
class UserCreate(BaseModel):
    email: str
    password: str
    full_name: Optional[str] = None

class Token(BaseModel):
    access_token: str
    token_type: str

class GoogleLoginRequest(BaseModel):
    token: str

class ProjectRead(BaseModel):
    id: int
    name: str
    created_at: str
    # We can add more fields as needed

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

# --- Auth Dependencies ---

async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], session: Session = Depends(get_session)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
        
    user = session.exec(select(User).where(User.email == email)).first()
    if user is None:
        raise credentials_exception
    return user

# --- Auth Endpoints ---

@app.post("/register", response_model=Token)
def register(user_in: UserCreate, session: Session = Depends(get_session)):
    # Check if user exists
    existing_user = session.exec(select(User).where(User.email == user_in.email)).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    hashed_password = get_password_hash(user_in.password)
    user = User(
        email=user_in.email,
        password_hash=hashed_password,
        full_name=user_in.full_name
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    
    # Generate token
    access_token = create_access_token(subject=user.email)
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/token", response_model=Token)
def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.email == form_data.username)).first()
    if not user or not user.password_hash or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(subject=user.email)
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/auth/google", response_model=Token)
def google_login(login_data: GoogleLoginRequest, session: Session = Depends(get_session)):
    try:
        # Verify the Google Token
        # If GOOGLE_CLIENT_ID is not set, it will accept any valid Google token (less secure but ok for dev/MVP if warned)
        client_id = os.getenv("GOOGLE_CLIENT_ID")
        
        id_info = id_token.verify_oauth2_token(
            login_data.token, 
            google_requests.Request(), 
            client_id
        )

        email = id_info.get("email")
        name = id_info.get("name")
        
        if not email:
             raise HTTPException(status_code=400, detail="Invalid Google Token: No email found")

        # Check if user exists
        user = session.exec(select(User).where(User.email == email)).first()
        
        if not user:
            # Register new user automatically
            user = User(
                email=email,
                full_name=name,
                password_hash=None # No password for Google users
            )
            session.add(user)
            session.commit()
            session.refresh(user)
        
        # Generate token
        access_token = create_access_token(subject=user.email)
        return {"access_token": access_token, "token_type": "bearer"}
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid Google Token: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Authentication error: {str(e)}")

@app.get("/users/me", response_model=User)
def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user

# --- Project Endpoints ---

@app.get("/projects", response_model=List[Project])
def list_projects(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    return current_user.projects

@app.post("/projects/deploy")
async def deploy_project(
    project_name: str, 
    file: UploadFile = File(...), 
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    # 1. Save file securely (simulating upload to MinIO or local fs for MVP)
    # Ensure upload directory exists
    upload_dir = "/tmp/uploads"
    os.makedirs(upload_dir, exist_ok=True)
    
    file_location = f"{upload_dir}/{current_user.id}_{project_name}_{file.filename}"
    with open(file_location, "wb+") as file_object:
        file_object.write(file.file.read())
    
    # 2. Create Project if not exists or get existing
    # Check if project name already exists for this user
    project = next((p for p in current_user.projects if p.name == project_name), None)
    
    if not project:
        project = Project(name=project_name, user_id=current_user.id)
        session.add(project)
        session.commit()
        session.refresh(project)
    
    # 3. Create Deployment
    deployment = Deployment(project_id=project.id, status="analyzing")
    session.add(deployment)
    session.commit()
    session.refresh(deployment)
    
    # 4. AI Analysis
    # In a real app, we'd unzip and inspect file structure.
    # Passing a dummy structure for now to get a plan.
    plan = analyze_code_and_get_plan("package.json, src/index.js")
    
    # 5. Send to Executor
    executor_url = os.getenv("EXECUTOR_URL", "http://executor:8001")
    payload = {
        "deployment_id": deployment.id,
        "project_name": f"user{current_user.id}_{project_name}", # Namespace project name
        "plan": plan
    }
    
    try:
        async with httpx.AsyncClient() as client:
            await client.post(f"{executor_url}/execute", json=payload)
            deployment.status = "deploying"
    except Exception as e:
        deployment.status = "failed"
        deployment.logs = f"Executor connection failed: {str(e)}"
    
    session.add(deployment)
    session.commit()
    
    return {"deployment_id": deployment.id, "status": deployment.status, "plan": plan}

@app.get("/deployments/{deployment_id}")
def get_deployment(
    deployment_id: int, 
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    deployment = session.get(Deployment, deployment_id)
    if not deployment:
        raise HTTPException(status_code=404, detail="Deployment not found")
        
    # Check ownership via project
    project = session.get(Project, deployment.project_id)
    if project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
        
    return deployment

from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, index=True)
    password_hash: Optional[str] = None
    full_name: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    projects: List["Project"] = Relationship(back_populates="user")

class Project(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    user_id: int = Field(foreign_key="user.id")
    user: Optional[User] = Relationship(back_populates="projects")
    deployments: List["Deployment"] = Relationship(back_populates="project")
    domains: List["Domain"] = Relationship(back_populates="project")
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Deployment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    project_id: int = Field(foreign_key="project.id")
    project: Optional[Project] = Relationship(back_populates="deployments")
    status: str = Field(default="pending") # pending, analyzing, deploying, live, failed
    logs: str = Field(default="")
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Domain(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    domain_name: str = Field(unique=True)
    project_id: int = Field(foreign_key="project.id")
    project: Optional[Project] = Relationship(back_populates="domains")
    is_custom: bool = Field(default=False) # True if custom domain, False if subdomain
    ssl_status: str = Field(default="pending") # pending, active, failed
    created_at: datetime = Field(default_factory=datetime.utcnow)

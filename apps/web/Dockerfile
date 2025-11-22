FROM node:18-alpine AS base

WORKDIR /app

COPY package.json ./
# In a real setup, we would copy lock files too
# COPY package-lock.json ./

RUN npm install

COPY . .

RUN npm run build

EXPOSE 3000

CMD ["npm", "start"]


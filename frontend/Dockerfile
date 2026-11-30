FROM node:20-alpine AS build
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm install
COPY . .
RUN npm run build

FROM node:20-alpine
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm install
COPY --from=build /app/dist ./dist
COPY vite.config.ts ./
ENV VITE_API_PROXY=http://api:8000
EXPOSE 8080
CMD ["npm", "run", "preview"]
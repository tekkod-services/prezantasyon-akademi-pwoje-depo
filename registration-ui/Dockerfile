# Build stage
FROM node:20-alpine AS build
WORKDIR /app
COPY package*.json .
COPY tsconfig.json .
COPY vite.config.ts .
COPY index.html .
COPY src ./src
RUN npm install && npm run build

# Run stage
FROM node:20-alpine
WORKDIR /app
ENV VITE_REGISTRATION_SERVICE_URL=${VITE_REGISTRATION_SERVICE_URL}
COPY --from=build /app /app
EXPOSE 5173
CMD ["npm","run","preview","--","--host","0.0.0.0"]

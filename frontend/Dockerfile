FROM node:20-alpine

WORKDIR /app

# Install dependencies
COPY package*.json ./
RUN npm ci

# Copy app
COPY . .

# Build for production
ENV NEXT_TELEMETRY_DISABLED 1
# RUN npm run build

# Expose port
EXPOSE 3000

# Start in development mode
CMD ["npm", "run", "dev"]

FROM node:20 AS builder

WORKDIR /app

COPY package*.json .
RUN npm install

COPY . .
RUN npm run build

EXPOSE 5173


FROM nginx:1.27

RUN rm /etc/nginx/conf.d/default.conf

COPY nginx/default.conf /etc/nginx/conf.d/

COPY --from=builder /app/dist /nginx/html

EXPOSE 80

CMD [ "nginx", "-g", "daemon off;" ]
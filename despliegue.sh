puerto=8019

#detener el contenedor
docker stop api-graficas

#Borra contenedor
docker rm api-graficas

#Construir la imagen
docker build -t img-api-graficas .

#Crear contenerdor
docker run -d --name api-graficas \
  -p $puerto:8000 \
  img-api-graficas

!! ПОСЛЕ КЛОНИРОВАНИЯ ЗАПОЛНИТЬ config.ini !!


1. Cоздать образ из исходника

docker build --tag scales-single-container:1.3 --no-cache . 
(находясь в директории с докер файлом или указать к нему полный путь вместо точки. --no-cache необязательная опция)

2. После сборки образа запустить команду, предварительно положив в директорию на хосте файл config.ini (в данном случае он расположен в директории /var/www/scales-docker/)

sudo docker run -d --name scales -p 8092:80 --mount type=bind,source=/var/www/scales-docker/config.ini,target=/app/backend/config.ini -e OPENBLAS_NUM_THREADS=1 --restart unless-stopped ttechdevelop/scales-single-container:1.3



Полезные команды для отладки:

docker logs имя контейнера -- посмотреть логи внутри контейнера 
docker images -- посмотреть список доступных образов
docker ps -a -- список всех контейнеров, в том числе упавших и всех остальных
docker kill/stop/start/restart/rm имя или id контейнера -- принудительно завершить/остановить/запустить/перезапустить/удалить(если нужно создать этот же контейнер но с другими опциями сначала нужно удалить)



Если есть необходимость запушить образ в registry для закрепления его слоев то нужно сначала создать аккаунт например в dockerhub и запушить туда свой образ. 
Команды: 


для начала авторизоваться в своем регистре (запросит логин пароль):
docker login


далее тегирование:
docker tag имя_созданного_образа:его_тег имя_пользователя_registry/имя_которое_будет_отображаться_у_образа_в_registry:его_тег

пример такой команды: docker tag scales-single-container:1.3 ttechdevelop/scales-single-container:1.3


далее выполнить push командой (приведен пример команды, подставляйте свои значения):
docker push ttechdevelop/scales-single-container:1.3  


когда нужно будет подтянуть себе образ (приведен пример команды, подставляйте свои значения):
docker pull ttechdevelop/scales-single-container:1.3
 
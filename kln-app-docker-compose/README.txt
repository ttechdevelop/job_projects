НИЖЕ ИНСТРУКЦИЯ ДЛЯ ЗАПУСКА ПРИЛОЖЕНИЯ В СЛУЧАЕ ЕСЛИ service НЕ НАСТРОЕН

для запуска приложения перейти в директорию с ним (корень) выполнить команду (если не настроена работа через systemctl)

cd /var/www/kln-docker/kln-app-docker-compose/

Команда для сборки образов и запуска контейнеров в detached режиме:
docker compose up --build -d 

-----------------------------------------------------------------------------------------------------------------------

Создание .service файла в директории /etc/systemd/system/:

sudo nano /etc/systemd/system/kln-app.service

Содержимое файла:

[Unit]
Description=Docker Compose application
Requires=docker.service
After=docker.service

[Service]
WorkingDirectory=/var/www/kln-docker/kln-app-docker-compose/
User=root
#Group=docker
ExecStart=/bin/bash -c "/usr/bin/docker compose up --build"
ExecStop=/usr/bin/docker compose down
Restart=on-failure

[Install]
WantedBy=multi-user.target

-----------------------------------------------------------------------------------------------------------------------

НИЖЕ ИНСТРУКЦИЯ ДЛЯ ЗАПУСКА ПРИЛОЖЕНИЯ В СЛУЧАЕ ЕСЛИ service НАСТРОЕН

в данном случае на сервере 172.20.0.25 служба уже создана. Ниже представлены команды для управления приложением через systemctl:

Стандартные команды systemctl:

sudo systemctl start kln-app.service -- для запуска

sudo systemctl enable kln-app.service -- для автозапуска

sudo systemctl restart kln-app.service -- в данном случае перезапуск подразумевает пересборку с поднятием контейнеров (если был отредактирован код и нужно чтобы изменения вступили в силу)
 
sudo systemctl stop kln-app.service -- для остановки

sudo systemctl disable kln-app.service --отключение автозапуска
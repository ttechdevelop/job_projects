// settings_goods.js

const goods_app = Vue.createApp({
    mixins: [fetchMixin],
    data() {
        return {
            isUpdating: false,
            pollingId: null,
            // НОВОЕ: Массив для хранения статусов обновлений
            update_statuses: [] 
        }
    },
    methods: {
        async checkUpdateStatus() {
            try {
                const response = await fetch('/api/goods/status');
                if (!response.ok) {
                    throw new Error(`Server responded with status ${response.status}`);
                }
                const data = await response.json();
                
                this.isUpdating = (data.db_lock === 'processing');
                
                // НОВОЕ: Сохраняем полученные статусы
                this.update_statuses = data.last_update || [];

            } catch (error) {
                console.error("Polling error:", error);
                // Если произошла ошибка опроса, на всякий случай разблокируем кнопки
                this.isUpdating = false;
                // И останавливаем опрос, чтобы не забивать консоль ошибками
                if (this.pollingId) {
                    clearInterval(this.pollingId);
                    this.pollingId = null; // сбрасываем ID
                }
            }
        },

        /**
         * Общая функция для запуска любого действия по обновлению.
         * @param {string} actionName - Имя действия (например, 'update_goods').
         * @param {string} successMessage - Сообщение для пользователя при успехе.
         */


        // НОВЫЙ МЕТОД: для удобного поиска даты по имени справочника
        getLastUpdate: function(name) {
            const status = this.update_statuses.find(s => s.name === name);
            if (status && status.last_update) {
                // Форматируем дату для красивого отображения
                const d = new Date(status.last_update);
                return d.toLocaleString('ru-RU'); // Выведет что-то вроде "15.07.2025, 10:30:00"
            }
            return 'никогда'; // Если дата еще не установлена
        },


        runUpdate(actionName, successMessage) {
            // Оптимистично блокируем кнопки сразу
            this.isUpdating = true;
            
            // Используем mixin для запроса, он покажет спиннер
            this.apiRequest('POST', '/api/goods', { 'action': actionName })
                .then(() => {
                    alert(successMessage);
                })
                .catch((error) => {
                    // Mixin уже покажет alert, но мы можем добавить логику, если нужно
                    console.error(`Failed to run action ${actionName}:`, error);
                })
                .finally(() => {
                    // В любом случае (успех или провал), проверяем актуальный статус с сервера.
                    // Это вернет isUpdating в правильное состояние.
                    this.checkUpdateStatus();
                });
        },

        // Переписываем все методы обновления, чтобы они использовали общую функцию
        UpdateGoods() {
            this.runUpdate('update_goods', 'Товары обновлены!');
        },
        UpdateCategories() {
            this.runUpdate('update_goods_categories', 'Категории обновлены!');
        },
        UpdateMUnits() {
            this.runUpdate('update_measure_units', 'Единицы измерения обновлены!');
        },
        UpdateSaleUnits() {
            this.runUpdate('update_sale_units', 'Места реализации обновлены!');
        },
        UpdateDivisions() {
            this.runUpdate('update_divisions', 'Отделы обновлены!');
        },
        UpdateDepartments() {
            this.runUpdate('update_departments', 'Подразделения обновлены!');
        },
    },
    /**
     * Хук, который выполняется при создании Vue-компонента.
     */
    created: function () {
        // Проверяем статус сразу при загрузке страницы
        this.checkUpdateStatus();
        // Запускаем периодический опрос каждые 3 секунды (3000 мс)
        this.pollingId = setInterval(this.checkUpdateStatus, 3000);
    },
    /**
     * Хук, который выполняется перед удалением компонента (например, при переходе на другую страницу).
     */
    beforeUnmount() {
        // Обязательно очищаем интервал, чтобы избежать утечек памяти и лишних запросов в фоне
        if (this.pollingId) {
            clearInterval(this.pollingId);
        }
    },
    delimiters: ['%%', '%%'],
});

const vm_goods = goods_app.mount('#goods');
goods_app.config.devtools = true;
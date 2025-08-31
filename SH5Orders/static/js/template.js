const template_app = Vue.createApp({
    data() {
        return {
            loading: true,
            departs: [],
            sunits: [],
            munits: [],
            items: [],
            template: {},
            new_item: { 'good': {}, 'amount': 1 },
            itemToDeleteId: null,
            itemToDeleteName: '',
            itemToDeleteType: '',
            fileToUpload: null,
            selectedCategory: 'all',
            selectedSupplier: 'all',
            sortKey: '',
            sortAsc: true,
            currentPage: 1,
            itemsPerPage: 25,
            ignoreUploadErrors: false,
            modal: {
                instance: null,
                title: '',
                body: '',
                type: 'info',
                showCancelButton: false,
                confirmButtonText: 'OK',
                cancelButtonText: 'Отмена',
                onConfirm: null
            },
            // Для хранения оригинального ID, если пользователь вводит неверное значение
            originalDepartmentIds: {}, 
        }
    },
    computed: {
        uniqueCategories() {
            if (!Array.isArray(this.items)) return [];
            const categories = this.items.map(item => item.group_name).filter(Boolean);
            return [...new Set(categories)].sort();
        },
        uniqueSuppliers() {
            if (!Array.isArray(this.items) || !Array.isArray(this.departs)) {
                return [];
            }
            const supplierIdsInTable = [...new Set(this.items.map(item => item.department_id))];
            const suppliers = this.departs.filter(depart => supplierIdsInTable.includes(depart.rid));
            return suppliers.sort((a, b) => a.name.localeCompare(b.name));
        },
        processedItems() {
            if (!Array.isArray(this.items)) {
                return [];
            }
            let processed = this.items.filter(item => {
                const categoryMatch = this.selectedCategory === 'all' || item.group_name === this.selectedCategory;
                const supplierMatch = this.selectedSupplier === 'all' || item.department_id === this.selectedSupplier;
                return categoryMatch && supplierMatch;
            });
            if (this.sortKey) {
                processed.forEach(item => {
                    if (!item.department_name) {
                        const dept = this.departs.find(d => d.rid === item.department_id);
                        item.department_name = dept ? dept.name : '';
                    }
                });
                processed.sort((a, b) => {
                    let valA = a[this.sortKey] || '';
                    let valB = b[this.sortKey] || '';
                    let comparison = valA.toString().localeCompare(valB.toString(), 'ru', { sensitivity: 'base' });
                    return this.sortAsc ? comparison : -comparison;
                });
            }
            return processed;
        },
        totalPages() {
            return Math.ceil(this.processedItems.length / this.itemsPerPage);
        },
        paginatedItems() {
            const start = (this.currentPage - 1) * this.itemsPerPage;
            const end = start + this.itemsPerPage;
            return this.processedItems.slice(start, end);
        },
        isItemsTableInvalid() {
            if (!this.items || this.items.length === 0) return false;
            return this.items.some(item => !item.amount || item.amount <= 0 || !item.department_id);
        },
        isNewItemFormInvalid() {
            return !this.new_item.good_rid || !this.new_item.amount || this.new_item.amount <= 0 || !this.new_item.department_id;
        },
        itemToDeleteTypeDisplay() {
            if (this.itemToDeleteType === 'item') return 'товаров';
            return '';
        }
    },
    watch: {
        processedItems() {
            if (this.currentPage > this.totalPages && this.totalPages > 0) {
                this.currentPage = this.totalPages;
            }
        },
        itemsPerPage() {
            this.currentPage = 1;
        },
        currentPage() {
        },
    },
    methods: {
        handlePageInput(value) {
            let page = parseInt(value, 10);
            if (isNaN(page) || page < 1) {
                page = 1;
            }
            if (page > this.totalPages && this.totalPages > 0) {
                page = this.totalPages;
            }
            this.currentPage = page;
        },
        nextPage() {
            if (this.currentPage < this.totalPages) this.currentPage++;
        },
        prevPage() {
            if (this.currentPage > 1) this.currentPage--;
        },
        sortBy(key) {
            if (this.sortKey === key) {
                if (this.sortAsc) { this.sortAsc = false; }
                else { this.sortKey = ''; }
            } else {
                this.sortKey = key;
                this.sortAsc = true;
            }
        },
        formatAmount(item) {
            const num = parseFloat(item.amount);
            if (!isNaN(num)) {
                item.amount = parseFloat(num.toFixed(2));
            }
        },
        setDeleteItem(type, id, name) {
            this.itemToDeleteType = type;
            this.itemToDeleteId = id;
            this.itemToDeleteName = name;
        },
        confirmAndDelete() {
            if (this.itemToDeleteType === 'item') {
                this.delete_item(this.itemToDeleteId);
            }
            const modalElement = document.getElementById('confirmDeleteModalTemplateItems');
            const modal = bootstrap.Modal.getInstance(modalElement);
            if (modal) {
                modal.hide();
            }
        },
        getData: function () {
            let lastPartOfPath = window.location.pathname.split("/").pop();
            let xmlhttp = new XMLHttpRequest();
            xmlhttp.open('GET', location.protocol + '//' + document.domain + ':' + location.port + '/api/template/' + lastPartOfPath, true);
            xmlhttp.send(null);
            xmlhttp.onreadystatechange = () => {
                if (xmlhttp.readyState == 4) {
                    if (xmlhttp.status == 200) {
                        let d = JSON.parse(xmlhttp.responseText);
                        this.departs = d.departs || [];
                        this.sunits = d.sunits || [];
                        this.munits = d.munits || [];
                        const itemsFromServer = d.items || [];
                        if (itemsFromServer.length > 0) {
                            itemsFromServer.forEach(item => {
                                item.supplierSearch = this.getDepartmentName(item.department_id);
                                item.showSuggestions = false;
                                item.suggestionIndex = -1;
                                this.formatAmount(item);
                            });
                        }
                        this.items = itemsFromServer;
                        this.template = d.template || {};
                    } else {
                        this.showModal({ title: 'Ошибка', body: 'Не удалось загрузить данные шаблона.', type: 'error' });
                    }
                    this.loading = false;
                }
            };
        },
        showModal(options) {
            this.modal.title = options.title || 'Уведомление';
            this.modal.body = options.body.replace(/\n/g, '<br>');
            this.modal.type = options.type || 'info';
            this.modal.showCancelButton = options.showCancelButton || false;
            this.modal.confirmButtonText = options.confirmButtonText || 'OK';
            this.modal.cancelButtonText = options.cancelButtonText || 'Отмена';
            this.modal.onConfirm = options.onConfirm || (() => {});

            if (!this.modal.instance) {
                this.modal.instance = new bootstrap.Modal(document.getElementById('infoModal'));
            }
            this.modal.instance.show();
        },
        handleModalConfirm() {
            if (typeof this.modal.onConfirm === 'function') {
                this.modal.onConfirm();
            }
            this.modal.instance.hide();
        },
        triggerFileUpload() {
            this.$refs.fileInput.click();
        },
        handleFileUpload(event) {
            this.fileToUpload = event.target.files[0];
        },
        clearFileSelection() {
            this.fileToUpload = null;
            if (this.$refs.fileInput) {
                this.$refs.fileInput.value = null;
            }
        },
        uploadTemplateFile() {
            if (!this.fileToUpload) {
                this.showModal({ title: 'Ошибка', body: 'Пожалуйста, выберите файл для загрузки.', type: 'error' });
                return;
            }
    
            this.loading = true;
            let lastPartOfPath = window.location.pathname.split("/").pop();
            let formData = new FormData();
            formData.append('file', this.fileToUpload);
    
            let xmlhttp = new XMLHttpRequest();
            xmlhttp.open('POST', location.protocol + '//' + document.domain + ':' + location.port + '/api/template/' + lastPartOfPath, true);
            
            xmlhttp.onload = () => {
                this.loading = false;
                
                if (xmlhttp.status === 200) {
                    this.showModal({ title: 'Успех!', body: 'Файл успешно загружен!' });
                    this.getData();
                    this.clearFileSelection();
                } else {
                    try {
                        const response = JSON.parse(xmlhttp.responseText);
                        let errorMessages = [];
                        for (const sheetName in response) {
                            if (Array.isArray(response[sheetName]) && response[sheetName].length > 0) {
                                errorMessages.push(`<b>Лист "${sheetName}":</b>`);
                                response[sheetName].forEach(error => {
                                    errorMessages.push(`  - ${error}`);
                                });
                            }
                        }
    
                        if (errorMessages.length > 0) {
                            const fullErrorMessage = "В файле обнаружены следующие ошибки:\n\n" + errorMessages.join('\n');
    
                            if (this.ignoreUploadErrors) {
                                this.showModal({
                                    title: 'Обнаружены ошибки',
                                    body: fullErrorMessage + '\n\nПропустить строки с ошибками и загрузить остальные?',
                                    type: 'error',
                                    showCancelButton: true,
                                    confirmButtonText: 'Загрузить',
                                    cancelButtonText: 'Отмена',
                                    onConfirm: () => {
                                        this.uploadWithForcedIgnore();
                                    }
                                });
                            } else {
                                this.showModal({
                                    title: 'Ошибка в файле',
                                    body: fullErrorMessage,
                                    type: 'error'
                                });
                                this.clearFileSelection();
                            }
                        } else {
                            this.showModal({ title: 'Ошибка', body: 'Произошла неизвестная ошибка при обработке файла.', type: 'error' });
                            this.clearFileSelection();
                        }
                    } catch (e) {
                        this.showModal({ title: 'Ошибка сервера', body: xmlhttp.responseText, type: 'error' });
                        this.clearFileSelection();
                    }
                }
            };
    
            xmlhttp.onerror = () => {
                this.loading = false;
                this.showModal({ title: 'Сетевая ошибка', body: 'Не удалось отправить файл.', type: 'error' });
                this.clearFileSelection();
            };
    
            xmlhttp.send(formData);
        },
        uploadWithForcedIgnore() {
            if (!this.fileToUpload) return;
    
            this.loading = true;
            let lastPartOfPath = window.location.pathname.split("/").pop();
            let formData = new FormData();
            formData.append('file', this.fileToUpload);
            formData.append('ignore_errors', 'true'); 
    
            let xmlhttp = new XMLHttpRequest();
            xmlhttp.open('POST', location.protocol + '//' + document.domain + ':' + location.port + '/api/template/' + lastPartOfPath, true);
    
            xmlhttp.onload = () => {
                this.loading = false;
                this.showModal({ title: 'Успешно', body: 'Корректные строки были загружены. Ошибочные строки пропущены.' });
                this.getData();
                this.clearFileSelection();
            };
    
            xmlhttp.onerror = () => {
                this.loading = false;
                this.showModal({ title: 'Сетевая ошибка', body: 'Не удалось выполнить повторную отправку.', type: 'error' });
                this.clearFileSelection();
            };
    
            xmlhttp.send(formData);
        },
        getDepartmentName(departmentId) {
        if (!departmentId) return '';
        const depart = this.departs.find(d => d.rid === departmentId);
        return depart ? depart.name : '';
        },

        filteredSuppliers(searchText) {
            if (!searchText) {
                return this.departs;
            }
            const lowerCaseSearch = searchText.toLowerCase();
            return this.departs.filter(supplier => 
                supplier.name.toLowerCase().includes(lowerCaseSearch)
            );
        },

        handleSupplierInput(item, value) {
            // Эта функция теперь проще, т.к. v-model уже обновил item.supplierSearch
            item.showSuggestions = true;
            item.suggestionIndex = -1;
        },

        showSuggestions(item) {
            // Сохраняем оригинальное значение
            this.originalDepartmentIds[item.id] = item.department_id;
            item.showSuggestions = true;
        },

        hideSuggestions(item) {
            setTimeout(() => {
                const foundSupplier = this.departs.find(d => d.name.toLowerCase() === item.supplierSearch.toLowerCase());
                if (foundSupplier) {
                    // Если введенный текст точно совпадает с именем поставщика
                    if (item.department_id !== foundSupplier.rid) {
                        item.department_id = foundSupplier.rid;
                        this.edit_item(item.id);
                    }
                    // Обновляем текст в input на каноническое имя (исправляет регистр)
                    item.supplierSearch = foundSupplier.name;
                } else {
                    // Если НЕ совпадает - возвращаем и ID, и ИМЯ к оригинальному значению
                    item.department_id = this.originalDepartmentIds[item.id];
                    item.supplierSearch = this.getDepartmentName(this.originalDepartmentIds[item.id]);
                }
                item.showSuggestions = false;
            }, 200);
        },

        toggleSuggestions(item) {
            item.showSuggestions = !item.showSuggestions;
            if (item.showSuggestions) {
                this.originalDepartmentIds[item.id] = item.department_id;
                // НЕ очищаем поиск, чтобы пользователь видел текущее значение
                // item.supplierSearch = ''; 
            }
        },

        selectSupplier(item, supplier) {
            item.department_id = supplier.rid;
            item.supplierSearch = supplier.name; // Обновляем текст в input
            item.showSuggestions = false;
            this.edit_item(item.id);
        },
        
        navigateSuggestions(item, direction) {
            const suggestions = this.filteredSuppliers(item.supplierSearch);
            if (!suggestions.length) return;
            
            if (direction === 'down') {
                item.suggestionIndex = (item.suggestionIndex + 1) % suggestions.length;
            } else if (direction === 'up') {
                item.suggestionIndex = (item.suggestionIndex - 1 + suggestions.length) % suggestions.length;
            }
        },

        selectSuggestion(item, index) {
            const suggestions = this.filteredSuppliers(item.supplierSearch);
            if (index >= 0 && index < suggestions.length) {
                this.selectSupplier(item, suggestions[index]);
            }
        },

        set_department() {
            let lastPartOfPath = window.location.pathname.split("/").pop();
            let xmlhttp = new XMLHttpRequest();
            xmlhttp.open('POST', location.protocol + '//' + document.domain + ':' + location.port + '/api/template/' + lastPartOfPath, true);
            xmlhttp.setRequestHeader("Content-Type", "application/json");
            xmlhttp.send(JSON.stringify(
                { 'action': 'set_department', 'id': this.template.id, 'department_id': this.template.department_id }
            ));
        },
        set_sunit() {
            let lastPartOfPath = window.location.pathname.split("/").pop();
            let xmlhttp = new XMLHttpRequest();
            xmlhttp.open('POST', location.protocol + '//' + document.domain + ':' + location.port + '/api/template/' + lastPartOfPath, true);
            xmlhttp.setRequestHeader("Content-Type", "application/json");
            xmlhttp.send(JSON.stringify(
                { 'action': 'set_sunit', 'id': this.template.id, 'sunit_id': this.template.sunit_id }
            ));
        },
        add_item() {
            if (this.isNewItemFormInvalid) {
                this.showModal({ title: 'Ошибка', body: 'Пожалуйста, заполните все поля для нового товара и убедитесь, что количество больше 0.', type: 'error' });
                return;
            }
            if (this.isItemsTableInvalid) {
                this.showModal({ title: 'Ошибка', body: 'Пожалуйста, исправьте ошибки в таблице товаров (количество должно быть больше 0 и поставщик должен быть выбран).', type: 'error' });
                return;
            }
            let lastPartOfPath = window.location.pathname.split("/").pop();
            let xmlhttp = new XMLHttpRequest();
            xmlhttp.open('POST', location.protocol + '//' + document.domain + ':' + location.port + '/api/template/' + lastPartOfPath, true);
            xmlhttp.setRequestHeader("Content-Type", "application/json");
            xmlhttp.send(JSON.stringify(
                { 'action': 'add_item', 'id': this.template.id, 'good_rid': this.new_item.good_rid, 'amount': this.new_item.amount, 'department_id': this.new_item.department_id, 'munit_id': this.new_item.good?.measure_rid }
            ));
            xmlhttp.onreadystatechange = () => {
                if (xmlhttp.readyState == 4 && xmlhttp.status == 200) {
                    this.getData();
                    this.new_item = {'good': {}, 'amount': 1};
                }
            };
        },
        edit_template_name() {
            let lastPartOfPath = window.location.pathname.split("/").pop();
            let xmlhttp = new XMLHttpRequest();
            xmlhttp.open('POST', location.protocol + '//' + document.domain + ':' + location.port + '/api/template/' + lastPartOfPath, true);
            xmlhttp.setRequestHeader("Content-Type", "application/json");
            xmlhttp.send(JSON.stringify(
                { 'action': 'edit_template_name', 'id': this.template.id, 'name': this.template.name }
            ));
        },
        get_good(id) {
            let lastPartOfPath = window.location.pathname.split("/").pop();
            let xmlhttp = new XMLHttpRequest();
            xmlhttp.open('POST', location.protocol + '//' + document.domain + ':' + location.port + '/api/template/' + lastPartOfPath, true);
            xmlhttp.setRequestHeader("Content-Type", "application/json");
            xmlhttp.send(JSON.stringify({'action': 'get_good', 'id': id}));
            xmlhttp.onreadystatechange = () => {
                if (xmlhttp.readyState == 4) {
                    if (xmlhttp.status == 404) {
                        this.new_item.good = {};
                    }
                    if (xmlhttp.status == 200) {
                        this.new_item.good = JSON.parse(xmlhttp.responseText);
                    }
                }
            };
        },
        delete_item(id) {
            let lastPartOfPath = window.location.pathname.split("/").pop();
            let xmlhttp = new XMLHttpRequest();
            xmlhttp.open('POST', location.protocol + '//' + document.domain + ':' + location.port + '/api/template/' + lastPartOfPath, true);
            xmlhttp.setRequestHeader("Content-Type", "application/json");
            xmlhttp.send(JSON.stringify(
                {'action': 'delete_item', 'template_id': this.template.id, 'item_id': id}
            ));
            xmlhttp.onreadystatechange = () => {
                if (xmlhttp.readyState == 4 && xmlhttp.status == 200) {
                    this.getData();
                }
            };
        },
        edit_item(id) {
            const item = this.items.find((i) => i.id == id);
            clearTimeout(item.editTimeout);
            item.editTimeout = setTimeout(() => {
                let lastPartOfPath = window.location.pathname.split("/").pop();
                let xmlhttp = new XMLHttpRequest();
                xmlhttp.open('POST', location.protocol + '//' + document.domain + ':' + location.port + '/api/template/' + lastPartOfPath, true);
                xmlhttp.setRequestHeader("Content-Type", "application/json");
                xmlhttp.send(JSON.stringify(
                    {'action': 'edit_item', 'template_id': this.template.id, 'item': item}
                ));
            }, 300);
        },
    },
    created: function () {
        this.getData();
    },
    delimiters: ['%%', '%%'],
});

const vm_template = template_app.mount('#template');
template_app.config.devtools = true;
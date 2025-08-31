const order_app = Vue.createApp({
    data() {
        return {
            loading: true,
            departs: [],
            sunits: [],
            munits: [],
            items: [],
            template: {},
            comment: '',
            date: new Date().toISOString().substr(0, 10),
            selectAll: false,
            selectedCategory: 'all',
            selectedSupplier: 'all',
            sortKey: '',
            sortAsc: true,
            currentPage: 1,
            itemsPerPage: 25,
        }
    },
    computed: {
        uniqueCategories() {
            if (!Array.isArray(this.items)) return [];
            return [...new Set(this.items.map(item => item.group_name).filter(Boolean))].sort();
        },
        uniqueSuppliers() {
            if (!Array.isArray(this.items)) return [];
            return [...new Set(this.items.map(item => item.department_name).filter(Boolean))].sort();
        },
        processedItems() {
            if (!Array.isArray(this.items)) return [];
            
            let processed = this.items.filter(item => {
                const categoryMatch = this.selectedCategory === 'all' || item.group_name === this.selectedCategory;
                const supplierMatch = this.selectedSupplier === 'all' || item.department_name === this.selectedSupplier;
                return categoryMatch && supplierMatch;
            });

            if (this.sortKey) {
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
            // Force input to visually update to the corrected value if it was invalid
            // This is handled by binding `:value="currentPage"` in the HTML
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
        toggleSelectAll() {
            // Now operates on paginatedItems to only select visible items
            this.paginatedItems.forEach(item => {
                const originalItem = this.items.find(i => i.id === item.id);
                if (originalItem) {
                    originalItem.checked = this.selectAll;
                }
            });
        },
        updateSelectAllState() {
            if (this.paginatedItems.length === 0) {
                this.selectAll = false;
                return;
            }
            this.selectAll = this.paginatedItems.every(item => item.checked);
        },
        formatAmount(item) {
            const num = parseFloat(item.amount);
            if (!isNaN(num)) {
                item.amount = parseFloat(num.toFixed(2));
            }
        },
        getData: function () {
            let lastPartOfPath = window.location.pathname.split("/").pop();
            let xmlhttp = new XMLHttpRequest();
            xmlhttp.open('GET', location.protocol + '//' + document.domain + ':' + location.port + '/api/order/' + lastPartOfPath, true);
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
                                // Add 'checked' property to each item for reactivity
                                item.checked = false; 
                                this.formatAmount(item);
                            });
                        }
                        this.items = itemsFromServer;

                        this.template = d.template || {};
                        this.template.department_name = this.departs.find(d => d.rid == this.template.department_id)?.name;
                        this.template.sunit_name = this.sunits.find(d => d.rid == this.template.sunit_id)?.name;
                    } else {
                        console.error("Failed to load data, status:", xmlhttp.status);
                        alert("Не удалось загрузить данные для заявки.");
                    }
                    this.loading = false;
                }
            };
        },
        order() {
            const checkedItems = this.items.filter(item => item.checked && item.amount > 0);

            if (checkedItems.length === 0) {
                alert("Пожалуйста, выберите хотя бы один товар с количеством больше нуля.");
                return;
            }

            const itemsByDepartment = checkedItems.reduce((acc, item) => {
                (acc[item.department_id] = acc[item.department_id] || []).push(item);
                return acc;
            }, {});

            let lastPartOfPath = window.location.pathname.split("/").pop();
            for (const dep_id in itemsByDepartment) {
                const itemsForOrder = itemsByDepartment[dep_id];
                let xmlhttp = new XMLHttpRequest();
                xmlhttp.open('POST', location.protocol + '//' + document.domain + ':' + location.port + '/api/order/' + lastPartOfPath, true);
                xmlhttp.setRequestHeader("Content-Type", "application/json");
                xmlhttp.send(JSON.stringify({
                    'action': 'order',
                    'items': itemsForOrder,
                    'department_id': this.template.department_id,
                    'sunit_id': this.template.sunit_id,
                    'comment': this.comment,
                    'date': this.date
                }));

                xmlhttp.onreadystatechange = () => {
                    if (xmlhttp.readyState == 4) {
                        alert(xmlhttp.responseText);
                        if (xmlhttp.status === 200) {
                           this.items.forEach(item => { item.checked = false; });
                           this.updateSelectAllState();
                        }
                    }
                };
            }
        },
    },
    created: function () {
        this.getData();
    },
    delimiters: ['%%', '%%'],
});

const vm_order = order_app.mount('#order');
order_app.config.devtools = true;
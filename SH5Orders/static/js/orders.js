// actual code/orders.js

const orders_app = Vue.createApp({
    data() {
        return {
            loading: false,
            orders: [],
            departments: [],
            // 'order' is renamed to 'selectedOrder' for clarity
            selectedOrder: null, // This will hold the data for the modal
            page_data: {
                number: 1,
                paginator: {
                    total_pages: 0,
                    per_page_limit: 0
                }
            },
            orderModal: null // To hold the Bootstrap Modal instance
        }
    },
    methods: {
        async apiRequest(method, url, body = null) {
            this.loading = true;
            try {
                const headers = { "Content-Type": "application/json" };
                const options = {
                    method: method,
                    headers: headers,
                };
                if (body) {
                    options.body = JSON.stringify(body);
                }
                const response = await fetch(location.protocol + '//' + document.domain + ':' + location.port + url, options);
                if (!response.ok) {
                    const errorText = await response.text();
                    throw new Error(errorText || `HTTP error! status: ${response.status}`);
                }
                return await response.json();
            } catch (error) {
                console.error("API Request failed:", error);
                alert("Ошибка при выполнении запроса: " + error.message);
                return null;
            } finally {
                this.loading = false;
            }
        },

        async getData() {
            const data = await this.apiRequest('POST', '/api/orders', {
                'action': 'get_orders',
                'page_data': this.page_data
            });

            if (data) {
                this.orders = data.orders;
                this.page_data = data.page_data;
                this.departments = data.departments;
                // Enrich orders with department and agent names
                this.orders.forEach(order => {
                    order.department_name = this.departments.find(d => d.rid == order.department_id)?.name;
                    order.agent_name = this.departments.find(d => d.rid == order.agent_id)?.name;
                });
            }
        },

        async get_order(rid) {
            const data = await this.apiRequest('POST', '/api/orders', {
                'action': 'get_order',
                'rid': rid
            });

            if (data) {
                // Format quantity in goods to 2 decimal places
                if (data.goods && data.goods.length > 0) {
                    data.goods.forEach(good => {
                       const num = parseFloat(good.quantity);
                       if (!isNaN(num)) {
                           good.quantity = num.toFixed(2);
                       }
                    });
                }
                this.selectedOrder = data;
                this.orderModal.show(); // Show the modal
            }
        },

        // Method to handle modal closing
        closeModal() {
            this.selectedOrder = null;
        },

        // Method to change page and fetch data
        changePage(pageNumber) {
            if (pageNumber > 0 && pageNumber <= this.page_data.paginator.total_pages) {
                this.page_data.number = pageNumber;
                this.getData();
            }
        }
    },
    mounted() {
        // Initialize the modal instance once the component is mounted
        const modalElement = document.getElementById('orderDetailModal');
        if (modalElement) {
            this.orderModal = new bootstrap.Modal(modalElement);
            // Add event listener to clear data when modal is hidden
            modalElement.addEventListener('hidden.bs.modal', this.closeModal);
        }
        this.getData(); // Initial data load
    },
    beforeUnmount() {
        // Clean up event listener to prevent memory leaks
        const modalElement = document.getElementById('orderDetailModal');
        if (modalElement) {
            modalElement.removeEventListener('hidden.bs.modal', this.closeModal);
        }
    },
    delimiters: ['%%', '%%'],
});

const vm_orders = orders_app.mount('#orders');
orders_app.config.devtools = true;
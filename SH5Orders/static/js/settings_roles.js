const roles_app = Vue.createApp({
    mixins: [fetchMixin],
    data() {
        return {
            roles: [],
            new_role: '',
            itemToDeleteId: null,
            itemToDeleteName: '',
            itemToDeleteType: '',
        }
    },
    computed: {
        itemToDeleteTypeDisplay() {
            if (this.itemToDeleteType === 'role') return 'Ролей';
            return '';
        }
    },
    methods: {
        getData: function () {
            this.apiRequest('GET', '/api/roles')
                .then(d => {
                    this.roles = d.roles;
                });
        },
        setDeleteItem(type, id, name) {
            this.itemToDeleteType = type;
            this.itemToDeleteId = id;
            this.itemToDeleteName = name;
        },
        confirmAndDelete() {
            let confirmed = false;
            if (this.itemToDeleteType === 'role') {
                this.delete_role_actual(this.itemToDeleteId);
                confirmed = true;
            }
            if (confirmed) {
                const modalElement = document.getElementById('confirmDeleteModalRoles'); // Уникальный ID
                const modal = bootstrap.Modal.getInstance(modalElement) || new bootstrap.Modal(modalElement);
                modal.hide();
            }
        },
        delete_role_actual(id) {
            this.apiRequest('POST', '/api/roles', { 'action': 'delete_role', 'id': id })
                .then(() => {
                    this.getData();
                    this.itemToDeleteId = null;
                    if (typeof vm_users !== 'undefined' && vm_users) {
                        vm_users.getData();
                    }
                });
        },
        add_role() {
            if (!this.new_role.trim()) return;
            this.apiRequest('POST', '/api/roles', { 'action': 'add_role', 'name': this.new_role })
                .then(() => {
                    this.getData();
                    this.new_role = '';
                });
        },
        edit_role(e) {
            this.apiRequest('POST', '/api/roles', { 'action': 'edit_role', 'id': e.target.name, 'name': e.target.value })
                .then(() => {
                    this.getData();
                });
        }
    },
    created: function () {
        this.getData();
    },
    delimiters: ['%%', '%%'],
});

const vm_roles = roles_app.mount('#roles');
roles_app.config.devtools = true;
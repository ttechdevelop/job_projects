const templates_app = Vue.createApp({
    mixins: [fetchMixin],
    data() {
        return {
            templates: [],
            users: [],
            new_template: '',
            modal_template: {},
            itemToDeleteId: null,
            itemToDeleteName: '',
            itemToDeleteType: '',
        }
    },
    computed: {
        itemToDeleteTypeDisplay() {
            if (this.itemToDeleteType === 'template') return 'Шаблонов';
            return '';
        }
    },
    methods: {
        getData: function () {
            this.apiRequest('GET', '/api/templates')
                .then(d => {
                    this.templates = d.templates;
                    this.users = d.users;
                });
        },
        modify_users() {
            const selectedUserIds = this.modal_template.selected_users
                .filter(u => u.checked === true)
                .map(u => ({id: u.id}));

            this.apiRequest('POST', '/api/templates', {
                'action': 'modify_users',
                'id': this.modal_template.id,
                'users': selectedUserIds
            }).then(() => {
                this.getData();
            });
        },
        set_modal(id) {
            const template = this.templates.find((t) => t.id === id);
            if (!template) return;

            this.modal_template = JSON.parse(JSON.stringify(template));

            this.modal_template.selected_users = this.users.map(user => {
                const isChecked = template.users.some(tUser => tUser.id === user.id);
                return {...user, checked: isChecked};
            });
        },
        setDeleteItem(type, id, name) {
            this.itemToDeleteType = type;
            this.itemToDeleteId = id;
            this.itemToDeleteName = name;
        },
        confirmAndDelete() {
            let confirmed = false;
            if (this.itemToDeleteType === 'template') {
                this.delete_template_actual(this.itemToDeleteId);
                confirmed = true;
            }
            if (confirmed) {
                const modalElement = document.getElementById('confirmDeleteModalTemplates'); // Уникальный ID
                const modal = bootstrap.Modal.getInstance(modalElement) || new bootstrap.Modal(modalElement);
                modal.hide();
            }
        },
        duplicate_template(id) {
            this.apiRequest('POST', '/api/templates', {'action': 'duplicate_template', 'id': id})
                .then(() => {
                    this.getData();
                });
        },
        delete_template_actual(id) {
            this.apiRequest('POST', '/api/templates', {'action': 'delete_template', 'id': id})
                .then(() => {
                    this.getData();
                    this.itemToDeleteId = null;
                });
        },
        add_template() {
            if (!this.new_template.trim()) return;
            this.apiRequest('POST', '/api/templates', {'action': 'add_template', 'name': this.new_template})
                .then(() => {
                    this.getData();
                    this.new_template = '';
                });
        }
    },
    created: function () {
        this.getData();
    },
    delimiters: ['%%', '%%'],
});

const vm_templates = templates_app.mount('#templates');
templates_app.config.devtools = true;
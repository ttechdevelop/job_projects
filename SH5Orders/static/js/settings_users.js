const users_app = Vue.createApp({
    mixins: [fetchMixin],
    data() {
        return {
            users: [],
            roles: [],
            new_user: '',
            itemToDeleteId: null,
            itemToDeleteName: '',
            itemToDeleteType: '',
        }
    },
    computed: {
        itemToDeleteTypeDisplay() {
            if (this.itemToDeleteType === 'user') return 'Пользователей';
            if (this.itemToDeleteType === 'role') return 'Ролей';
            return '';
        }
    },
    methods: {
        getData: function () {
            this.apiRequest('GET', `/api/users`)
                .then(d => {
                    this.users = d.users;
                    // Ensure password field exists and is empty initially
                    this.users.forEach(user => {
                        user.password = '';
                    });
                    this.roles = d.roles;
                })
                .catch(error => {
                    console.error("Error fetching users:", error);
                });
        },
        setDeleteItem(type, id, name) {
            this.itemToDeleteType = type;
            this.itemToDeleteId = id;
            this.itemToDeleteName = name;
        },
        confirmAndDelete() {
            let confirmed = false;
            if (this.itemToDeleteType === 'user') {
                this.delete_user(this.itemToDeleteId);
                confirmed = true;
            }
            // Logic for deleting roles should stay in its own component (settings_roles.js)
            // to avoid mixing concerns.
            
            if (confirmed) {
                const modalElement = document.getElementById('confirmDeleteModalUsers');
                const modal = bootstrap.Modal.getInstance(modalElement) || new bootstrap.Modal(modalElement);
                modal.hide();
            }
        },
        delete_user(id) {
            this.apiRequest('POST', '/api/users', { 'action': 'delete_user', 'id': id })
                .then(() => {
                    this.getData();
                    this.itemToDeleteId = null;
                });
        },
        edit_user_role(user_id, role_id) {
            this.apiRequest('POST', '/api/users', { 'action': 'edit_user_role', 'user_id': user_id, 'role_id': role_id })
                .then(() => {
                    // No need to reload all data, just a confirmation is enough.
                    // Or let the backend handle the response if needed.
                });
        },
        // MODIFIED: The method now accepts the user object directly.
        edit_password(user) {
            // If the password field is empty or just spaces, do nothing.
            if (!user.password || user.password.trim() === '') {
                return;
            }

            this.apiRequest('POST', '/api/users', { 
                'action': 'edit_password', 
                'id': user.id, 
                'password': user.password.trim() // Send trimmed password
            })
            .then((response) => {
                if(response && response.result === 'ok'){
                    alert('Пароль обновлен!');
                } else {
                   alert(response.error || 'Произошла ошибка.');
                }
                // Clear the password field in the UI after the request.
                user.password = '';
            });
        },
        add_user() {
            if (!this.new_user.trim()) return;
            this.apiRequest('POST', '/api/users', { 'action': 'add_user', 'name': this.new_user })
                .then(() => {
                    this.getData();
                    this.new_user = '';
                });
        },
        edit_name(e) {
            const userId = e.target.name;
            const newName = e.target.value.trim();

            if (!newName) {
                this.getData(); // Reload to revert if name is cleared
                return;
            }
            
            this.apiRequest('POST', '/api/users', { 'action': 'edit_name', 'id': userId, 'name': newName })
                .then(() => {
                    // Success, no action needed as UI is already updated.
                });
        }
    },
    created: function () {
        this.getData();
    },
    delimiters: ['%%', '%%'],
});

const vm_users = users_app.mount('#users');
users_app.config.devtools = true;
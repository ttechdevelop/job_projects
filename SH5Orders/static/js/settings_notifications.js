const notifications_app = Vue.createApp({
    mixins: [fetchMixin],
    data() {
        return {
            departments: [],
            channels: [],
            modal_channel: {}
        }
    },
    methods: {
        getData: function () {
            this.apiRequest('GET', '/api/notifications')
                .then(d => {
                    this.departments = d.departments;
                    this.channels = d.channels;
                });
        },
        modify_departments() {
            const selectedDepartmentIds = this.modal_channel.selected_departments
                .filter(d => d.checked === true)
                .map(d => (d.rid));

            this.apiRequest('POST', '/api/notifications', {
                'action': 'modify_departments',
                'channel_id': this.modal_channel.channel_id,
                'departments': selectedDepartmentIds
            }).then(() => {
                this.getData();
            });
        },
        set_modal_departments(channel_id) {
            const channel = this.channels.find((t) => t.channel_id === channel_id);
            if (!channel) return;

            this.modal_channel = JSON.parse(JSON.stringify(channel));

            this.modal_channel.selected_departments = this.departments.map(depart => {
                return {
                    ...depart,
                    checked: channel.departments.some(tDepart => tDepart.rid === depart.rid)
                };
            });
        },
        delete_channel(channel_id) {
            this.apiRequest('POST', '/api/notifications', {
                'action': 'delete_channel',
                'channel_id': channel_id
            }).then(() => {
                this.getData();
            });
        },
    },
    created: function () {
        this.getData();
    },
    delimiters: ['%%', '%%'],
});

const vm_notifications = notifications_app.mount('#notifications');
notifications_app.config.devtools = true;
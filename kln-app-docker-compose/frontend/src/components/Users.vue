<template>
  <div class="common-container">
    <div class="header">
      <img class="back-icon" src="@/assets/img/windy.png" @click="goBack" alt="Назад" />
      <h1>Пользователи</h1>
    </div>

    <h3>Список пользователей</h3>

    <Pagination
      :page="page"
      :totalPages="totalPages"
      :searchQuery="searchQuery"
      @update:page="page = $event"
      @update:searchQuery="searchQuery = $event"
    />

    <div class="table-wrapper">
      <table>
        <thead>
          <tr>
            <th v-if="currentUserRole === 2">Выбрать</th>
            <th>Имя</th>
            <th>ФИО</th>
            <th>Telegram</th>
            <th>Роль</th>
          </tr>
        </thead>
        <tbody v-if="currentUserRole === '2'">
          <tr v-for="user in paginatedUsers" :key="user.id">
            <td><input type="checkbox" v-model="selected" :value="user.id" /></td>
            <td><input v-model="user.name" /></td>
            <td><input v-model="user.russian_name" /></td>
            <td><input v-model="user.telegram" /></td>
            <td>
              <select v-model="user.role">
                <option v-for="r in roles" :key="r.id" :value="r.id">{{ r.role }}</option>
              </select>
            </td>
          </tr>
        </tbody>

        <tbody v-else>
          <tr v-for="user in paginatedUsers" :key="user.id">
            <td>{{ user.name }}</td>
            <td>{{ user.russian_name }}</td>
            <td>{{ user.telegram }}</td>
            <td>{{ getRoleName(user.role) }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="actions" v-if="currentUserRole === '2'">
      <button class="edit" @click.prevent="updateUsers">Редактировать</button>
      <button class="delete" @click.prevent="deleteUsers">Удалить</button>
    </div>

    <div class="forms-container">
      <div class="add-user-form">
        <h3>Добавить пользователя</h3>
        <form class="add-form" @submit.prevent="addUser">
            <input v-model="newUser.name" placeholder="Логин" />
            <small v-if="errors.name" class="error-message">{{ errors.name }}</small>

            <input v-model="newUser.russian_name" placeholder="ФИО" />
            <small v-if="errors.russian_name" class="error-message">{{ errors.russian_name }}</small>

            <select v-model="newUser.role" @change="onRoleChange">
                <option disabled value="">Выберите роль пользователя</option>
                <option v-for="r in availableRoles" :key="r.id" :value="r.id">{{ r.role }}</option>
            </select>
            <small v-if="errors.role" class="error-message">{{ errors.role }}</small>

            <input
                v-if="showPasswordField"
                v-model="newUser.password"
                type="password"
                placeholder="Пароль"
            />
            <small v-if="showPasswordField && errors.password" class="error-message">{{ errors.password }}</small>

            <input
                v-if="showPasswordField"
                v-model="newUser.telegram"
                placeholder="Telegram (необязательно)"
            />

            <button type="submit">Добавить</button>
        </form>
      </div>

      <div class="add-user-form" v-if="currentUserRole === '2'">
        <h3>Сменить пароль</h3>
        <form class="add-form" @submit.prevent="changePassword">
          <select v-model="passwordForm.user_id">
            <option disabled value="">Выберите пользователя</option>
            <option
              v-for="u in users.filter(u => u.role === '2' || u.role === '3')"
              :key="u.id"
              :value="u.id"
            >
              {{ u.russian_name }} ({{ u.name }})
            </option>
          </select>
          <input
            v-model="passwordForm.new_password"
            type="password"
            placeholder="Новый пароль"
            required
          />
          <button type="submit">Изменить</button>
        </form>
      </div>
    </div>
  </div>
</template>

<script>
import Pagination from './Pagination.vue';

export default {
  components: { Pagination },
  data() {
    return {
      users: [],
      roles: [],
      selected: [],
      page: 1,
      pageSize: 6,
      searchQuery: '',
      newUser: {
        name: '',
        russian_name: '',
        role: '',
        password: '',
        telegram: ''
      },
      showPasswordField: false,
      passwordForm: {
        user_id: '',
        new_password: ''
      },
      errors: {
        name: '',
        russian_name: '',
        role: '',
        password: ''
        },
      currentUserRole: ''
    };
  },
  computed: {
    filteredUsers() {
      const q = this.searchQuery.toLowerCase();
      return this.users.filter(u =>
        (u.name && u.name.toLowerCase().includes(q)) ||
        (u.russian_name && u.russian_name.toLowerCase().includes(q)) ||
        (u.telegram && u.telegram.toLowerCase().includes(q)) ||
        (this.getRoleName(u.role).toLowerCase().includes(q))
      );
    },
    paginatedUsers() {
      const start = (this.page - 1) * this.pageSize;
      return this.filteredUsers.slice(start, start + this.pageSize);
    },
    totalPages() {
      return Math.ceil(this.filteredUsers.length / this.pageSize);
    },
    availableRoles() {
      if (this.currentUserRole === '3') {
        return this.roles.filter(r => r.id === '1');
      }
      return this.roles;
    }
  },
  mounted() {
    this.fetchUsers();
    fetch('/api/user', { credentials: 'include' })
      .then(res => res.json())
      .then(data => {
        if (data.role) this.currentUserRole = String(data.role);
      });
    this.fetchRoles();
  },
  methods: {
    goBack() {
      this.$router.push('/settings');
    },
    fetchUsers() {
      fetch('/api/users/full', { credentials: 'include' })
        .then(res => res.json())
        .then(data => this.users = data);
    },
    fetchRoles() {
      fetch('/api/roles', { credentials: 'include' })
        .then(res => res.json())
        .then(data => this.roles = data);
    },
    getRoleName(id) {
      const role = this.roles.find(r => r.id == id);
      return role ? role.role : '';
    },
    updateUsers() {
      const updated = this.users.filter(u => this.selected.includes(u.id));
      fetch('/api/users/update', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify(updated)
      }).then(async res => {
        if (!res.ok) {
          const data = await res.json();
          alert(data.msg || 'Ошибка при обновлении');
          return;
        }

        this.selected = [];
        this.fetchUsers();
      });
    },
    deleteUsers() {
      fetch('/api/users/delete', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify(this.selected)
      }).then(() => {
        this.selected = [];
        this.fetchUsers();
      });
    },
    onRoleChange() {
      this.showPasswordField = this.newUser.role === '2' || this.newUser.role === '3';
    },
    addUser() {
        this.errors = { name: '', russian_name: '', role: '', password: '' };

        if (!this.newUser.name) {
            this.errors.name = 'Логин обязателен';
        }

        if (!this.newUser.russian_name) {
            this.errors.russian_name = 'ФИО обязательно';
        }

        if (!this.newUser.role) {
            this.errors.role = 'Выберите роль';
        }

        if (this.showPasswordField && !this.newUser.password) {
            this.errors.password = 'Пароль обязателен';
        }

        if (Object.values(this.errors).some(e => e)) return;

        fetch('/api/users/add', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            credentials: 'include',
            body: JSON.stringify(this.newUser)
        })
            .then(async res => {
            const data = await res.json();

            if (!res.ok) {
                if (data.msg && data.msg.toLowerCase().includes('логин')) {
                this.errors.name = data.msg;
                } else {
                alert(data.msg || 'Ошибка при добавлении');
                }
                return;
            }

            this.newUser = {
                name: '',
                russian_name: '',
                role: '',
                password: '',
                telegram: ''
            };
            this.showPasswordField = false;
            this.fetchUsers();
            })
            .catch(err => {
            console.error(err);
            alert('Произошла ошибка при добавлении пользователя');
            });
        },
    changePassword() {
      if (!this.passwordForm.user_id || !this.passwordForm.new_password) return;

    fetch('/api/users/password', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify(this.passwordForm)
      }).then(() => {
        this.passwordForm = { user_id: '', new_password: '' };
        alert('Пароль обновлён');
      });
    }
  }
};
</script>

<style scoped src="@/assets/css/common.css"></style>

<style scoped>
.common-container {
  max-width: 1000px !important;
}

.add-form {
  flex-direction: column;
}

.forms-container {
  display: flex;
  gap: 150px;
  margin-top: 30px;
  flex-wrap: wrap;
  border-top: 1px solid #444;
}

.change-password-form {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.add-user-form {
  flex: 1;
}

input,
select {
  padding: 6px;
  border: 1px solid #ccc;
  border-radius: 6px;
  font-size: 0.95rem;
}

.table-wrapper {
  overflow-x: auto;
  width: 100%;
}

</style>

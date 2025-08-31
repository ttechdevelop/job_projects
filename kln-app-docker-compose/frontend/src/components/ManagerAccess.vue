<template>
  <div class="common-container">
    <div class="header">
      <img class="back-icon" src="@/assets/img/windy.png" @click="goBack" alt="Назад" />
      <h1>Менеджеры</h1>
    </div>

    <h3>Список менеджеров</h3>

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
            <th>Выбрать</th>
            <th>Менеджер</th>
            <th>Ресторан</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="entry in paginatedAccess" :key="entry.id">
            <td><input type="checkbox" v-model="selected" :value="entry.id" /></td>
            <td>{{ entry.user }}</td>
            <td>
              <select v-model="entry.restaurant">
                <option v-for="r in restaurants" :key="r.id" :value="r.id">{{ r.name }}</option>
              </select>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="actions">
      <button class="edit" @click.prevent="updateAccess">Редактировать</button>
      <button class="delete" @click.prevent="deleteAccess">Удалить</button>
    </div>

    <h3>Добавить менеджера</h3>
    <form class="add-form" @submit.prevent="addAccess">
      <select v-model="selectedUser">
        <option disabled value="">Выберите менеджера</option>
        <option v-for="user in managers" :key="user.id" :value="user.id">{{ user.russian_name }}</option>
      </select>
      <select v-model="selectedRestaurant">
        <option disabled value="">Выберите ресторан</option>
        <option v-for="r in restaurants" :key="r.id" :value="r.id">{{ r.name }}</option>
      </select>
      <button type="submit">Добавить</button>
    </form>
    <small v-if="errors.access" class="error-message">{{ errors.access }}</small>
  </div>
</template>

<script>
import Pagination from './Pagination.vue';

export default {
  components: { Pagination },
  data() {
    return {
      accessList: [],
      selected: [],
      page: 1,
      pageSize: 5,
      managers: [],
      restaurants: [],
      selectedUser: '',
      selectedRestaurant: '',
      searchQuery: '',
      errors: {
        access: ''
      }
    };
  },
  computed: {
    filteredAccess() {
      return this.accessList.filter(entry =>
        entry.user.toLowerCase().includes(this.searchQuery.toLowerCase()) ||
        this.getRestaurantName(entry.restaurant).toLowerCase().includes(this.searchQuery.toLowerCase())
      );
    },
    paginatedAccess() {
      const start = (this.page - 1) * this.pageSize;
      return this.filteredAccess.slice(start, start + this.pageSize);
    },
    totalPages() {
      return Math.ceil(this.filteredAccess.length / this.pageSize);
    }
  },
  mounted() {
    this.fetchRestaurants().then(() => {
      this.fetchAccess();
    });
    this.fetchManagers();
  },
  methods: {
    goBack() {
      this.$router.push('/settings');
    },
    async fetchRestaurants() {
      const res = await fetch('/api/restaurants', { credentials: 'include' });
      this.restaurants = await res.json();
    },
    fetchAccess() {
      fetch('/api/access/manager', { credentials: 'include' })
        .then(res => res.json())
        .then(data => {
          this.accessList = data.map(entry => {
            const match = this.restaurants.find(r => r.name === entry.restaurant);
            return {
              id: entry.id,
              user: entry.user,
              restaurant: match ? match.id : ''
            };
          });
        });
    },
    fetchManagers() {
      fetch('/api/users?role=manager', { credentials: 'include' })
        .then(res => res.json())
        .then(data => this.managers = data);
    },
    updateAccess() {
      const updated = this.accessList
        .filter(entry => this.selected.includes(entry.id))
        .map(entry => ({ id: entry.id, restaurant: entry.restaurant }));

      if (!updated.length) {
        this.fetchAccess(); 
        return;
      }

      fetch('/api/access/update', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify(updated)
      })
        .then(async res => {
          const data = await res.json();
          if (!res.ok) {
            alert(data.msg || 'Ошибка при обновлении');
            return;
          }

          this.selected = [];
          this.fetchAccess();
        });
    },
    deleteAccess() {
      fetch('/api/access/delete', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify(this.selected)
      }).then(() => {
        this.selected = [];
        this.fetchAccess();
      });
    },
    addAccess() {
      this.errors.access = '';

      if (!this.selectedUser || !this.selectedRestaurant) {
        this.errors.access = 'Выберите менеджера и ресторан';
        return;
      }

      const payload = [
        {
          user_id: this.selectedUser,
          restaurant_id: this.selectedRestaurant
        }
      ];

      fetch('/api/access/add', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify(payload)
      })
        .then(async res => {
          const data = await res.json();

          if (!res.ok) {
            this.errors.access = data.msg || 'Ошибка при добавлении';
            return;
          }

          if (data.skipped.length) {
            this.errors.access = 'Этот менеджер уже назначен на выбранный ресторан';
            return;
          }

          this.selectedUser = '';
          this.selectedRestaurant = '';
          this.errors.access = '';
          this.fetchAccess();
        })
        .catch(err => {
          console.error(err);
          this.errors.access = 'Произошла ошибка при добавлении';
        });
    },
    getRestaurantName(id) {
      const r = this.restaurants.find(r => r.id === id);
      return r ? r.name : '';
    }
  }
};
</script>

<style scoped src="@/assets/css/common.css"></style>

<style scoped>

select {
  font-size: 15px;
}
</style>
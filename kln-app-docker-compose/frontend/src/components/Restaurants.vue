<template>
  <div class="common-container">
    <div class="header">
      <img class="back-icon" src="@/assets/img/windy.png" @click="goBack" alt="Назад" />
      <h1>Редактор Ресторанов</h1>
    </div>

    <h3>Список ресторанов</h3>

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
            <th>Ресторан</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="restaurant in paginatedRestaurants" :key="restaurant.id">
            <td><input type="checkbox" v-model="selected" :value="restaurant.id" /></td>
            <td><input v-model="restaurant.name" class="table-text-input" /></td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="actions">
      <button class="edit" @click.prevent="updateRestaurants">Редактировать</button>
      <button class="delete" @click.prevent="deleteRestaurants">Удалить</button>
    </div>

    <h3>Добавить ресторан</h3>
    <form class="add-form" @submit.prevent="addRestaurant">
      <input v-model="newRestaurant" placeholder="Название ресторана" />
      <button type="submit">Добавить</button>
    </form>
    <small v-if="errors.newRestaurant" class="error-message">{{ errors.newRestaurant }}</small>
  </div>
</template>

<script>
import Pagination from './Pagination.vue';

export default {
  components: { Pagination },
  data() {
    return {
      restaurants: [],
      selected: [],
      newRestaurant: '',
      page: 1,
      pageSize: 6,
      searchQuery: '',
      errors: {
        newRestaurant: ''
      }
    };
  },
  computed: {
    filteredRestaurants() {
      return this.restaurants.filter(r =>
        r.name.toLowerCase().includes(this.searchQuery.toLowerCase())
      );
    },
    paginatedRestaurants() {
      const start = (this.page - 1) * this.pageSize;
      return this.filteredRestaurants.slice(start, start + this.pageSize);
    },
    totalPages() {
      return Math.ceil(this.filteredRestaurants.length / this.pageSize);
    }
  },
  mounted() {
    this.fetchRestaurants();
  },
  methods: {
    goBack() {
      this.$router.push('/settings');
    },
    fetchRestaurants() {
      fetch('/api/restaurants', { credentials: 'include' })
        .then(res => res.json())
        .then(data => this.restaurants = data);
    },
    updateRestaurants() {
      const updated = this.restaurants.filter(r => this.selected.includes(r.id));

      fetch('/api/restaurants/update', {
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
          this.fetchRestaurants();
        });
    },
    deleteRestaurants() {
      fetch('/api/restaurants/delete', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify(this.selected)
      }).then(() => {
        this.selected = [];
        this.fetchRestaurants();
      });
    },
    addRestaurant() {
      this.errors.newRestaurant = '';

      if (!this.newRestaurant.trim()) {
        this.errors.newRestaurant = 'Введите название ресторана';
        return;
      }

      fetch('/api/restaurants/add', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({ name: this.newRestaurant })
      })
        .then(async res => {
          const data = await res.json();

          if (!res.ok) {
            if (data.msg) {
              this.errors.newRestaurant = data.msg;
            } else {
              alert('Ошибка при добавлении');
            }
            return;
          }

          this.newRestaurant = '';
          this.errors.newRestaurant = '';
          this.fetchRestaurants();
          this.page = 1;
        })
        .catch(err => {
          console.error(err);
          alert('Ошибка при добавлении ресторана');
        });
    }
  }
};
</script>

<style scoped src="@/assets/css/common.css"></style>

<style scoped>
input {
  font-size: 15px;
}
</style>
<template>
  <div class="common-container">
    <div class="header">
      <img class="back-icon" src="@/assets/img/windy.png" @click="goBack" alt="Назад" />
      <h1>Редактирование результатов</h1>
    </div>

    <form class="filters" @submit.prevent="fetchResults">
      <div class="date-range">
        <label>
          С даты:
          <input type="date" v-model="filters.date_start" required />
        </label>
        <label>
          По дату:
          <input type="date" v-model="filters.date_end" required />
        </label>
      </div>

      <div class="selects-row">
        <div class="select-container">
          <label>Официанты:
            <select v-model="filters.user_id" multiple size="10">
              <option v-for="u in sortedUsers" :key="u.id" :value="u.id">
                {{ u.russian_name }} ({{ u.restaurant_name || 'Не привязан' }})
              </option>
            </select>
          </label>
          <p v-if="errors.user_id" class="error-text">Выберите хотя бы одного официанта</p>
          <div class="select-buttons">
            <button type="button" @click="selectAll('user_id', sortedUsers.map(u => u.id))">Все</button>
            <button type="button" @click="clearAll('user_id')">Очистить</button>
          </div>
        </div>

        <div class="select-container">
          <label>Рестораны:
            <select v-model="filters.restaurant_id" multiple size="10">
              <option v-for="r in restaurants" :key="r.id" :value="r.id">{{ r.name }}</option>
            </select>
          </label>
          <p v-if="errors.restaurant_id" class="error-text">Выберите хотя бы один ресторан</p>
          <div class="select-buttons">
            <button type="button" @click="selectAll('restaurant_id', restaurants.map(r => r.id))">Все</button>
            <button type="button" @click="clearAll('restaurant_id')">Очистить</button>
          </div>
        </div>
      </div>

      <button type="submit" :disabled="isLoading"><span v-if="isLoading" class="spinner"></span>Показать</button>
    </form>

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
            <th>Дата</th>
            <th>Пользователь</th>
            <th>Ресторан</th>
            <th>Чеклист</th>
            <th>Вопрос</th>
            <th>Оценка</th>
          </tr>
        </thead>
        <tbody v-if="paginatedResults.length > 0">
            <tr v-for="entry in paginatedResults" :key="entry.id">
                <td><input type="checkbox" v-model="selected" :value="entry.id" /></td>
                <td>{{ entry.time }}</td>
                <td>{{ entry.user }}</td>
                <td>{{ entry.restaurant }}</td>
                <td>{{ entry.checklist }}</td>
                <td>{{ entry.question }}</td>
                <td>
                  <select v-model="entry.answer">
                    <option :value="1">Да</option>
                    <option :value="0">Нет</option>
                  </select>
                </td>
            </tr>
        </tbody>
        <tbody v-else>
          <tr>
            <td colspan="7" style="text-align: center; padding: 20px; color: #999;">
              Ничего не найдено или ещё не выполнен запрос
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="actions">
      <button class="edit" @click="editSelected">Редактировать</button>
      <button class="delete" @click="deleteSelected">Удалить</button>
    </div>
  </div>
</template>

<script>
import Pagination from './Pagination.vue';

export default {
  components: { Pagination },
  data() {
    return {
      filters: {
        date_start: '',
        date_end: '',
        user_id: [],
        restaurant_id: []
      },
      users: [],
      restaurants: [],
      results: [],
      selected: [],
      page: 1,
      pageSize: 10,
      searchQuery: '',
      errors: {
        user_id: false,
        restaurant_id: false
      },
      isLoading: false 
    };
  },
  computed: {
    sortedUsers() {
      return this.users.sort((a, b) => a.restaurant_name.localeCompare(b.restaurant_name));
    },
    filteredResults() {
      const q = this.searchQuery.toLowerCase();
      return this.results.filter(r =>
        r.time.toLowerCase().includes(q) ||
        r.user.toLowerCase().includes(q) ||
        r.restaurant.toLowerCase().includes(q) ||
        r.checklist.toLowerCase().includes(q) ||
        r.question.toLowerCase().includes(q) ||
        (r.answer === 1 ? 'да' : 'нет').includes(q)
      );
    },
    paginatedResults() {
      const start = (this.page - 1) * this.pageSize;
      return this.filteredResults.slice(start, start + this.pageSize);
    },
    totalPages() {
      return Math.ceil(this.filteredResults.length / this.pageSize);
    }
  },
  mounted() {
    this.fetchInitialData();
  },
  methods: {
    goBack() {
      this.$router.push('/results');
    },
    async fetchInitialData() {
      const [usersRes, restRes] = await Promise.all([
      fetch('/api/users_with_restaurants?role=waiter', { credentials: 'include' }),
      fetch('/api/restaurants', { credentials: 'include' })
      ]);
      this.users = await usersRes.json();
      this.restaurants = await restRes.json();
    },
    async fetchResults() {
      this.errors.user_id = !this.filters.user_id.length;
      this.errors.restaurant_id = !this.filters.restaurant_id.length;

      if (!this.filters.date_start || !this.filters.date_end || this.errors.user_id || this.errors.restaurant_id) {
        return;
      }

      this.isLoading = true;

      const payload = {
        date_start: this.filters.date_start,
        date_end: this.filters.date_end,
        user_id: this.filters.user_id,
        restaurant_id: this.filters.restaurant_id
      };

      const res = await fetch('/api/results', {
        method: 'POST',
        credentials: 'include',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });

      if (res.ok) {
        this.results = await res.json();
        this.page = 1;
      }

      this.isLoading = false;
    },
    selectAll(field, values) {
      this.filters[field] = values;
    },
    clearAll(field) {
      this.filters[field] = [];
    },
    editSelected() {
      const toUpdate = this.results.filter(r => this.selected.includes(r.id)).map(r => ({
      id: r.id,
      mark: r.answer
      }));

      if (!toUpdate.length) return;

      fetch('/api/results/update', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify(toUpdate)
      }).then(() => {
      this.selected = [];
      });
    },
    deleteSelected() {
      if (!this.selected.length) return;

      fetch('/api/results/delete', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify(this.selected)
      }).then(() => {
      this.selected = [];
      this.fetchResults();
      });
    }
  }
};
</script>

<style scoped src="@/assets/css/common.css"></style>

<style scoped>
.common-container {
  max-width: 1200px !important;
}

.table-wrapper th,
.table-wrapper td {
  padding: 10px;
  text-align: left;
  border-bottom: 1px solid #ddd;
}

.table-wrapper tr:nth-child(even) {
  background: #f9f9f9;
}

table {
  background: #fff;
}
</style>

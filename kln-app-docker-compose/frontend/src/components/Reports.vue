<template>
  <div class="common-container">
    <div class="header">
      <img class="back-icon" src="@/assets/img/windy.png" @click="goBack" alt="Назад" />
      <h1>Просмотр отчётов</h1>
    </div>

    <form class="filters" @submit.prevent="fetchReports">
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
          <label>
            Официанты:
            <select v-model="filters.user_id" multiple size="10" >
              <option
                v-for="u in sortedUsers"
                :key="u.id"
                :value="u.id"
              >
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
          <label>
            Рестораны:
            <select v-model="filters.restaurant_id" multiple size="10" >
              <option
                v-for="r in restaurants"
                :key="r.id"
                :value="r.id"
              >
                {{ r.name }}
              </option>
            </select>
          </label>
          <p v-if="errors.restaurant_id" class="error-text">Выберите хотя бы один ресторан</p>
          <div class="select-buttons">
            <button type="button" @click="selectAll('restaurant_id', restaurants.map(r => r.id))">Все</button>
            <button type="button" @click="clearAll('restaurant_id')">Очистить</button>
          </div>
        </div>

        <div class="select-container">
          <label>
            Чеклисты:
            <select v-model="filters.checklist_id" multiple size="5">
              <option
                v-for="c in checklists"
                :key="c.id"
                :value="c.id"
              >
                {{ c.checklist_name }}
              </option>
            </select>
          </label>
          <p v-if="errors.checklist_id" class="error-text">Выберите хотя бы один чеклист</p>
          <div class="select-buttons">
            <button type="button" @click="selectAll('checklist_id', checklists.map(c => c.id))">Все</button>
            <button type="button" @click="clearAll('checklist_id')">Очистить</button>
          </div>
        </div>
      </div>

      <button type="submit" :disabled="isLoading"><span v-if="isLoading" class="spinner"></span>Показать</button>
    </form>

    <Pagination
      :page="currentPage"
      :total-pages="totalPages"
      :search-query="searchQuery"
      @update:page="currentPage = $event"
      @update:searchQuery="searchQuery = $event"
    />

    <div class="table-wrapper">
      <table>
        <thead>
          <tr>
            <th>Официант</th>
            <th>Менеджер</th>
            <th>Дата и время</th>
            <th>Ресторан</th>
            <th>Чеклист</th>
            <th>Оценка (%)</th>
          </tr>
        </thead>
        <tbody v-if="reports.length > 0">
          <tr v-for="row in paginatedReports" :key="row.time + row.russianname">
            <td>{{ row.russianname }}</td>
            <td>{{ row.manager }}</td>
            <td>{{ row.time }}</td>
            <td>{{ row.restaurantname }}</td>
            <td>{{ row.check_name }}</td>
            <td>{{ row.score_percent }}%</td>
          </tr>
        </tbody>
        <tbody v-else>
          <tr>
            <td colspan="6" style="text-align: center; padding: 20px; color: #999;">
              Ничего не найдено или ещё не выполнен запрос
            </td>
          </tr>
        </tbody>
      </table>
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
        restaurant_id: [],
        checklist_id: []
      },
      users: [],
      restaurants: [],
      checklists: [],
      reports: [],
      errors: {
        user_id: false,
        restaurant_id: false,
        checklist_id: false
      },
      currentPage: 1,
      itemsPerPage: 25,
      searchQuery: '',
      isLoading: false
    };
  },
  methods: {
    goBack() {
      this.$router.push('/results');
    },
    async fetchInitialData() {
      const [usersRes, restRes, checklistsRes] = await Promise.all([
        fetch('/api/users_with_restaurants?role=waiter', { credentials: 'include' }),
        fetch('/api/restaurants', { credentials: 'include' }),
        fetch('/api/checklists', { credentials: 'include' })
      ]);

      this.users = await usersRes.json();
      this.restaurants = await restRes.json();
      this.checklists = await checklistsRes.json();
    },
    async fetchReports() {
      this.errors = {
        user_id: false,
        restaurant_id: false,
        checklist_id: false
      };

      let hasError = false;

      if (!this.filters.user_id.length) {
        this.errors.user_id = true;
        hasError = true;
      }
      if (!this.filters.restaurant_id.length) {
        this.errors.restaurant_id = true;
        hasError = true;
      }
      if (!this.filters.checklist_id.length) {
        this.errors.checklist_id = true;
        hasError = true;
      }

      if (hasError) {
        return;
      }

      this.isLoading = true;

      const res = await fetch('/api/reports', {
        method: 'POST',
        credentials: 'include',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(this.filters)
      });

      if (res.ok) {
        this.reports = await res.json();
      }

      this.isLoading = false;
    },
    selectAll(field, values) {
      this.filters[field] = values;
    },
    clearAll(field) {
      this.filters[field] = [];
    }
  },
  computed: {
    sortedUsers() {
      return this.users.sort((a, b) => a.restaurant_name.localeCompare(b.restaurant_name));
    },
    filteredReports() {
      const q = this.searchQuery.toLowerCase();
      return this.reports.filter(row =>
        Object.values(row).some(val =>
          String(val).toLowerCase().includes(q)
        )
      );
    },
    paginatedReports() {
      const start = (this.currentPage - 1) * this.itemsPerPage;
      return this.filteredReports.slice(start, start + this.itemsPerPage);
    },
    totalPages() {
      return Math.ceil(this.filteredReports.length / this.itemsPerPage) || 1;
    }
  },
  mounted() {
    this.fetchInitialData();
  }
};
</script>

<style scoped src="@/assets/css/common.css"></style>

<style scoped>
.common-container {
  max-width: 1300px !important;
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
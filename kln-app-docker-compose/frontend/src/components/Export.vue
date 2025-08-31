<template>
  <div class="common-container">
    <div class="header">
      <img class="back-icon" src="@/assets/img/windy.png" @click="goBack" alt="Назад" />
      <h1>Экспорт отчётов</h1>
    </div>

    <div class="block">
      <h3>Фильтр по дате для полного списка</h3>
      <form @submit.prevent="downloadFullReport">
        <div class="input_place">
          Дата с:
          <input v-model="fullReport.date_start" type="date" :class="{ error: errorsFull.date_start }" />
          <div v-if="errorsFull.date_start" class="error-message">Поле обязательно</div>
        </div>
        <div class="input_place">
          Дата по:
          <input v-model="fullReport.date_end" type="date" :class="{ error: errorsFull.date_end }" />
          <div v-if="errorsFull.date_end" class="error-message">Поле обязательно</div>
        </div>
        <button type="submit" class="results-but">Скачать полный Excel</button>
      </form>
    </div>

    <div class="block">
      <h3>Фильтр для сохранения в Excel</h3>
      <form @submit.prevent="downloadFilteredReport">
        <div class="input_place">
          Дата с:
          <input v-model="filteredReport.date_start" type="date" :class="{ error: errors.date_start }" />
          <div v-if="errors.date_start" class="error-message">Поле обязательно</div>
        </div>

        <div class="input_place">
          Дата по:
          <input v-model="filteredReport.date_end" type="date" :class="{ error: errors.date_end }" />
          <div v-if="errors.date_end" class="error-message">Поле обязательно</div>
        </div>

        <div class="input_place">
          Пользователи:
          <select v-model="filteredReport.users" multiple size="10" :class="{ error: errors.users }">
            <option v-for="user in users" :key="user.id" :value="user.id">
              {{ user.russian_name }} - {{ user.restaurant_name || 'Не назначен' }}
            </option>
          </select>
          <div v-if="errors.users" class="error-message">Выберите хотя бы одного официанта</div>
          <div class="select-buttons">
            <button type="button" @click="selectAll('users', users.map(u => u.id))" class="results-but">Все</button>
            <button type="button" @click="clearAll('users')" class="results-but">Очистить</button>
          </div>
        </div>

        <div class="input_place">
          Рестораны:
          <select v-model="filteredReport.restaurants" multiple size="12" :class="{ error: errors.restaurants }">
            <option v-for="res in restaurants" :key="res.id" :value="res.id">{{ res.name }}</option>
          </select>
          <div v-if="errors.restaurants" class="error-message">Выберите хотя бы один ресторан</div>
          <div class="select-buttons">
            <button type="button" @click="selectAll('restaurants', restaurants.map(r => r.id))" class="results-but">Все</button>
            <button type="button" @click="clearAll('restaurants')" class="results-but">Очистить</button>
          </div>
        </div>

        <div class="input_place">
          Чеклисты:
          <select v-model="filteredReport.checklists" multiple size="5" :class="{ error: errors.checklists }">
            <option v-for="cl in checklists" :key="cl.id" :value="cl.id">{{ cl.checklist_name }}</option>
          </select>
          <div v-if="errors.checklists" class="error-message">Выберите хотя бы один чеклист</div>
          <div class="select-buttons">
            <button type="button" @click="selectAll('checklists', checklists.map(c => c.id))" class="results-but">Все</button>
            <button type="button" @click="clearAll('checklists')" class="results-but">Очистить</button>
          </div>
        </div>

        <button type="submit" class="results-but">Скачать отфильтрованный Excel</button>
      </form>
    </div>
  </div>
</template>

<script>
export default {
  name: "Exports",
  data() {
    return {
      users: [],
      restaurants: [],
      checklists: [],
      fullReport: {
        date_start: '',
        date_end: ''
      },
      filteredReport: {
        date_start: '',
        date_end: '',
        users: [],
        restaurants: [],
        checklists: []
      },
      errors: {
        date_start: false,
        date_end: false,
        users: false,
        restaurants: false,
        checklists: false
      },
      errorsFull: {
        date_start: false,
        date_end: false
      }
    };
  },
  mounted() {
    this.fetchUsers();
    this.fetchRestaurants();
    this.fetchChecklists();
  },
  methods: {
    goBack() {
      this.$router.push('/results');
    },
    selectAll(field, values) {
      this.filteredReport[field] = values;
    },
    clearAll(field) {
      this.filteredReport[field] = [];
    },
    async fetchUsers() {
      const res = await fetch('/api/users_with_restaurants?role=waiter', { credentials: 'include' });
      const data = await res.json();

      this.users = data.sort((a, b) => {
        const aKey = `${a.restaurant_name.toLowerCase()}_${a.russian_name.toLowerCase()}`;
        const bKey = `${b.restaurant_name.toLowerCase()}_${b.russian_name.toLowerCase()}`;
        return aKey.localeCompare(bKey);
      });
    },
    async fetchRestaurants() {
      const res = await fetch('/api/restaurants', { credentials: 'include' });
      this.restaurants = await res.json();
    },
    async fetchChecklists() {
      const res = await fetch('/api/checklists', { credentials: 'include' });
      this.checklists = await res.json();
    },
    downloadFullReport() {
      const { date_start, date_end } = this.fullReport;

      this.errorsFull.date_start = !date_start;
      this.errorsFull.date_end = !date_end;

      if (this.errorsFull.date_start || this.errorsFull.date_end) return;

      const params = new URLSearchParams(this.fullReport).toString();

      fetch(`/api/results/full?${params}`, {
        method: 'GET',
        credentials: 'include'
      })
      .then(res => res.blob())
      .then(blob => {
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = "full_results.xlsx";
        link.click();
      });
    },
    downloadFilteredReport() {
      const { date_start, date_end, users, restaurants, checklists } = this.filteredReport;

      this.errors = {
        date_start: !date_start,
        date_end: !date_end,
        users: users.length === 0,
        restaurants: restaurants.length === 0,
        checklists: checklists.length === 0
      };

      const hasError = Object.values(this.errors).some(err => err);
      if (hasError) return;

      const body = { ...this.filteredReport };

      fetch(`/api/results/filtered`, {
        method: 'POST',
        body: JSON.stringify(body),
        headers: { 'Content-Type': 'application/json' }
      })
      .then(res => res.blob())
      .then(blob => {
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = "filtered_results.xlsx";
        link.click();
      });
    }
  }
};
</script>

<style scoped src="@/assets/css/common.css"></style>

<style scoped>
.common-container {
  max-width: 900px !important;
}

h3 {
  margin-top: 0px !important;
}
</style>

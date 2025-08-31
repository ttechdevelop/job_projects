<template>
  <div class="common-container">
    <div class="header">
      <img class="back-icon" src="@/assets/img/windy.png" @click="goBack" alt="Назад" />
      <h1>Гистограмма</h1>
    </div>

    <div class="block">
      <h3>Фильтр для построения гистограммы</h3>
      <form @submit.prevent="fetchHistogramData">
        <div class="input_place">
          Дата с:
          <input v-model="filters.date_start" type="date" :class="{ error: errors.date_start }" />
          <div v-if="errors.date_start" class="error-message">Поле обязательно</div>
        </div>
        <div class="input_place">
          Дата по:
          <input v-model="filters.date_end" type="date" :class="{ error: errors.date_end }" />
          <div v-if="errors.date_end" class="error-message">Поле обязательно</div>
        </div>

        <div class="input_place">
          Пользователь:
          <select v-model="filters.user" :class="{ error: errors.user }">
            <option disabled value="">Выберите пользователя</option>
            <option v-for="user in users" :key="user.id" :value="user.id">
              {{ user.russian_name }} - {{ user.restaurant_name || 'Не назначен' }}
            </option>
          </select>
          <div v-if="errors.user" class="error-message">Выберите пользователя</div>
        </div>

        <div class="input_place">
          Ресторан:
          <select v-model="filters.restaurant" :class="{ error: errors.restaurant }">
            <option disabled value="">Выберите ресторан</option>
            <option v-for="res in restaurants" :key="res.id" :value="res.id">{{ res.name }}</option>
          </select>
          <div v-if="errors.restaurant" class="error-message">Выберите ресторан</div>
        </div>

        <div class="input_place">
          Чеклист:
          <select v-model="filters.checklist" :class="{ error: errors.checklist }">
            <option disabled value="">Выберите чеклист</option>
            <option v-for="cl in checklists" :key="cl.id" :value="cl.id">{{ cl.checklist_name }}</option>
          </select>
          <div v-if="errors.checklist" class="error-message">Выберите чеклист</div>
        </div>

        <button type="submit" class="results-but">Построить гистограмму</button>
      </form>
    </div>

    <div class="block" v-if="chartData.length">
      <h3>Результат</h3>
      <canvas ref="chartCanvas"></canvas>
      <div class="button-group">
        <button @click="downloadChart('png')" class="results-but">Скачать как PNG</button>
        <button @click="downloadChart('jpeg')" class="results-but">Скачать как JPEG</button>
      </div>
    </div>
  </div>
</template>

<script>
import { Chart, BarController, BarElement, CategoryScale, LinearScale, Title, Tooltip } from 'chart.js';
import ChartDataLabels from 'chartjs-plugin-datalabels';
Chart.register(BarController, BarElement, CategoryScale, LinearScale, Title, Tooltip);
Chart.register(ChartDataLabels);

export default {
  name: 'Histogram',
  data() {
    return {
      filters: {
        date_start: '',
        date_end: '',
        user: '',
        restaurant: '',
        checklist: '',
        chartTitle: ''
      },
      users: [],
      restaurants: [],
      checklists: [],
      errors: {
        date_start: false,
        date_end: false,
        user: false,
        restaurant: false,
        checklist: false
      },
      chart: null,
      chartData: []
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
      const res = await fetch('/api/restaurants');
      this.restaurants = await res.json();
    },
    async fetchChecklists() {
      const res = await fetch('/api/checklists');
      this.checklists = await res.json();
    },
    validateForm() {
      const { date_start, date_end, user, restaurant, checklist } = this.filters;
      this.errors = {
        date_start: !date_start,
        date_end: !date_end,
        user: !user,
        restaurant: !restaurant,
        checklist: !checklist
      };
      return !Object.values(this.errors).some(Boolean);
    },
    async fetchHistogramData() {
      if (!this.validateForm()) return;

      const res = await fetch('/api/results/graph', {
        method: 'POST',
        body: JSON.stringify(this.filters),
        headers: { 'Content-Type': 'application/json' }
      });

      const json = await res.json();

      if (!json.data || json.data.length === 0) {
        alert('Нет данных для отображения');
        return;
      }

      this.chartData = json.data;
      const formattedDateStart = new Date(this.filters.date_start).toLocaleDateString('ru-RU');
      const formattedDateEnd = new Date(this.filters.date_end).toLocaleDateString('ru-RU');
      const checklist = this.checklists.find(cl => cl.id === this.filters.checklist);
      const restaurant = this.restaurants.find(r => r.id === this.filters.restaurant);
      const user = this.users.find(u => u.id === this.filters.user);
      this.chartTitle = `КЛН - ${checklist?.checklist_name || ''}, ресторан ${restaurant?.name || ''}, за период с ${formattedDateStart} по ${formattedDateEnd}
      Официант: ${user?.russian_name || 'Не выбран'}`;
      
      await this.$nextTick();
      this.renderChart();
    },
    renderChart() {
      const ctx = this.$refs.chartCanvas.getContext('2d');
      if (this.chart) {
        this.chart.destroy();
      }

      const labels = this.chartData.map(item => item.date);
      const values = this.chartData.map(item => item.percent);

      this.chart = new Chart(ctx, {
        type: 'bar',
        data: {
          labels,
          datasets: [{
            label: 'Процент от максимального балла',
            data: values,
            backgroundColor: '#27ae60',
            hoverBackgroundColor: '#00FF7F',
          }]
        },
        options: {
          responsive: true,
          scales: {
            y: {
              beginAtZero: true,
              title: { display: true, text: '%' }
            },
            x: {
              title: { display: true, text: 'Дата' }
            }
          },
          plugins: {
            legend: { display: true },
            title: {
              display: true,
              text: this.chartTitle, 
              padding: { top: 10, bottom: 20 },
              font: {
                size: 16,
                family: 'Verdana, sans-serif',
                weight: 'bold'
              }
            },
            datalabels: {
              anchor: 'center',
              align: 'middle',  
              color: '#333',  
              font: {
                size: 12,
                weight: 'bold',
              },
              formatter: (value) => value.toFixed(1),  
              rotation: -90,  
              padding: {
                top: 0,
                bottom: 0
              },
              clip: true,
              offset: 5 
            }
          }
        }
      });
    },
    downloadChart(format) {
      if (!this.chart) return;

      const canvas = this.chart.canvas;
      const link = document.createElement('a');
      const user = this.users.find(user => user.id === this.filters.user);
      const userName = user?.russian_name || 'histogram';
      const fileName = `${userName}_histogram.${format}`;

      if (format === 'jpeg') {
        const tmpCanvas = document.createElement('canvas');
        const width = canvas.width;
        const height = canvas.height;
        tmpCanvas.width = width;
        tmpCanvas.height = height;

        const ctx = tmpCanvas.getContext('2d');
        ctx.fillStyle = '#ffffff';
        ctx.fillRect(0, 0, width, height);
        ctx.drawImage(canvas, 0, 0);

        link.href = tmpCanvas.toDataURL('image/jpeg', 1.0);
      } else {
        link.href = canvas.toDataURL('image/png');
      }

      link.download = fileName;
      link.click();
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
  margin-top: 0px;
}
  
.button-group {
  display: flex;
  justify-content: center;
  gap: 20px;
  margin-top: 20px;
}
</style>
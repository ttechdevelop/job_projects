<template>
  <div>
    <div>Текущий пользователь: <span class="red_text">{{ russianName }}</span></div>
    <div class="wrapper">
      <div @click="goBack" class="box">
          <a class="box-link">
            <img src="@/assets/img/windy.png" alt="Назад" />
            <span>Назад</span>
          </a>
        </div>
      <div @click="goToExport" class="box">
        <a class="box-link">
          <img src="@/assets/img/export.png" alt="Экспорт в Excel" />
          <span>Экспорт в Excel</span>
        </a>
      </div>
      <div @click="goToReports" class="box">
        <a class="box-link">
          <img src="@/assets/img/report.png" alt="Просмотр отчетов" />
          <span>Просмотр отчетов</span>
        </a>
      </div>
      <div @click="goToHistogram" class="box">
        <a class="box-link">
          <img src="@/assets/img/histogram.png" alt="Гистограма по официанту" />
          <span>Гистограма по официанту</span>
        </a>
      </div>
      <div @click="goToUpdateResults" class="box" v-if="role == 2">
        <a class="box-link">
          <img src="@/assets/img/edit.png" alt="Редактор результатов" />
          <span>Редактор результатов</span>
        </a>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      russianName: "Загрузка...",
      role: null
    };
  },
  mounted() {
    fetch('/api/user', {
      credentials: 'include'  
    })
      .then(response => response.json())
      .then(data => {
        if (data.russian_name) {
          this.russianName = data.russian_name;
          this.role = data.role; 
        } else {
          this.russianName = "Гость";
          this.role = null;
        }
      })
      .catch(() => {
        this.russianName = "Ошибка загрузки";
        this.role = null;
      });
  },
  name: 'ResultsMenu',
  methods: {
    goBack() {
      this.$router.push('/dashboard');
    },
    goToExport() {
      this.$router.push('/results/export');
    },
    goToReports() {
      this.$router.push('/results/reports');    
    },
    goToHistogram() {
      this.$router.push('/results/histogram');
    },
    goToUpdateResults() {
      this.$router.push('/results/update-results');    
    },
  }
};
</script>

<style scoped src="@/assets/css/menu.css"></style>


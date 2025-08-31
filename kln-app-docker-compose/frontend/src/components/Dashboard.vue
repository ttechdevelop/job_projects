<template>
  <div>
    <div>Текущий пользователь: <span class="red_text">{{ russianName }}</span></div>
    <div class="wrapper">
      <div class="box" @click="logout">
        <a href="#" class="box-link">
          <img src="@/assets/img/door.png" alt="Выход" />
          <span>Выход</span>
        </a>
      </div>
      <div @click="goToResults" class="box">
        <a>
          <img src="@/assets/img/racingflags.png"alt="Результаты">Результаты
        </a>
      </div>
      <div @click="goToConstructor" class="box" v-if="role == 2">
        <a>
          <img src="@/assets/img/browser.png" alt="Опросы">Опросы
        </a>
      </div>
      <div @click="goToSettings" class="box">
        <a>
          <img src="@/assets/img/settings.png" alt="Настройки">Настройки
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
  methods: {
    logout() {
      fetch('/api/logout', {
        method: 'POST',
        credentials: 'include'
      })
        .then(() => {
          this.$router.replace('/login'); 
        });
    },
    goToResults() {
      this.$router.push('/results');
    },
    goToConstructor() {
      this.$router.push('/constructor');
    },
    goToSettings() {
      this.$router.push('/settings');
    },
  }
};
</script>

<style scoped src="@/assets/css/menu.css"></style>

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
        
        <div @click.prevent="goToRestaurants" class="box" v-if="role == 2">
          <a href="#">
            <img src="@/assets/img/star.png" alt="Рестораны">Рестораны
          </a>
        </div>
        <div @click.prevent="goToUsers" class="box">
          <a href="#">
            <img src="@/assets/img/profle.png" alt="Пользователи">Пользователи
          </a>
        </div>
        <div @click.prevent="goToAccessManager" class="box" v-if="role == 2">
          <a href="#">
            <img src="@/assets/img/briefcase.png" alt="Назначить менеджера">Назначить менеджера
          </a>
        </div>
        <div @click.prevent="goToAccessWaiter" class="box">
          <a href="#">
            <img src="@/assets/img/running.png" alt="Назначить официанта">Назначить официанта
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
      goBack() {
        this.$router.push('/dashboard');
      },
      goToRestaurants() {
        this.$router.push('/settings/restaurants');
      },
      goToUsers() {
        this.$router.push('/settings/users');
      },
      goToAccessManager() {
        this.$router.push('/settings/access-manager');
      },
      goToAccessWaiter() {
        this.$router.push('/settings/access-waiter');
      }
    }
  };
  </script>
  
  <style scoped src="@/assets/css/menu.css"></style>

  
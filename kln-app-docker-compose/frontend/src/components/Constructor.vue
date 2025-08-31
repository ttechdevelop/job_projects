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
  
        <div @click.prevent="goToQuestionsEditor" class="box">
          <a href="#">
            <img src="@/assets/img/document.png" alt="Редактор вопросов">Редактор вопросов
          </a>
        </div>
        <div @click.prevent="goToChecklistsEditor" class="box">
          <a href="#">
            <img src="@/assets/img/clipboard.png" alt="Редактор чеклистов">Редактор чеклистов
          </a>
        </div>
        <div @click.prevent="goToPollsConstructor" class="box">
          <a href="#">
            <img src="@/assets/img/contacts.png" alt="Конструктор опросов">Конструктор опросов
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
      goToQuestionsEditor() {
        this.$router.push('/constructor/questions');
      },
      goToChecklistsEditor() {
        this.$router.push('/constructor/checklists');
      },
      goToPollsConstructor() {
        this.$router.push('/constructor/polls-constructor');      
      }
    }
  };
  </script>
  
  <style scoped src="@/assets/css/menu.css"></style>

  
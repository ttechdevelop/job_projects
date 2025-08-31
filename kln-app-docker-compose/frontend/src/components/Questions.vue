<template>
  <div class="common-container">
    <div class="header">
      <img class="back-icon" src="@/assets/img/windy.png" @click="goBack" alt="Назад" />
      <h1>Редактор Вопросов</h1>
    </div>

    <h3>Список вопросов</h3>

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
            <th>Вопрос</th>
            <th>Оценка</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="q in paginatedQuestions" :key="q.id">
            <td><input type="checkbox" v-model="selected" :value="q.id" /></td>
            <td><textarea v-model="q.text" class="question-textarea"></textarea></td>
            <td><input v-model.number="q.max_value" class="score-input" type="number" min="1" max="10" @input="validateScore(q)" @keypress="onlyDigits($event)" /></td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="actions">
      <button class="edit" @click.prevent="updateQuestions">Редактировать</button>
      <button class="delete" @click.prevent="deleteQuestions">Удалить</button>
    </div>

    <h3>Добавить вопрос</h3>
    <form class="add-form" @submit.prevent="addQuestion">
      <div class="form-row">
          <input v-model="newQuestion.text" type="text" class="question-input" placeholder="Введите новый вопрос"/>
          <input v-model.number="newQuestion.max_value" type="number" min="1" max="10" @input="validateScore(newQuestion)" @keypress="onlyDigits($event)" placeholder="Оценка" class="score-input" />
          <button type="submit">Добавить</button>
      </div>
    </form>
    <small v-if="errors.text" class="error-message">{{ errors.text }}. </small>
    <small v-if="errors.max_value" class="error-message">{{ errors.max_value }}</small>
  </div>
</template>

<script>
import Pagination from './Pagination.vue';

export default {
  components: { Pagination },
  data() {
    return {
      questions: [],
      selected: [],
      newQuestion: {
        text: '',
        max_value: ''
      },
      page: 1,
      pageSize: 5,
      searchQuery: '',
      errors: {
        text: '',
        max_value: ''
      }
    };
  },
  computed: {
      filteredQuestions() {
          return this.questions.filter(q =>
          q.text.toLowerCase().includes(this.searchQuery.toLowerCase())
          );
      },
      paginatedQuestions() {
          const start = (this.page - 1) * this.pageSize;
          return this.filteredQuestions.slice(start, start + this.pageSize);
      },
      totalPages() {
          return Math.ceil(this.filteredQuestions.length / this.pageSize);
      }
  },
  mounted() {
    this.fetchQuestions();
  },
  methods: {
    goBack() {
      this.$router.push('/constructor');
    },
    fetchQuestions() {
      fetch('/api/questions', { credentials: 'include' })
        .then(res => res.json())
        .then(data => this.questions = data);
    },
    updateQuestions() {
      const updated = this.questions.filter(q => this.selected.includes(q.id));
      fetch('/api/questions/update', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify(updated)
      }).then(() => {
        this.selected = [];
        this.fetchQuestions();
      });
    },
    deleteQuestions() {
      fetch('/api/questions/delete', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify(this.selected)
      }).then(() => {
        this.selected = [];
        this.fetchQuestions();
      });
    },
    addQuestion() {
      this.errors = { text: '', max_value: '' };

      if (!this.newQuestion.text.trim()) {
        this.errors.text = 'Введите текст вопроса';
      }

      if (!this.newQuestion.max_value || isNaN(this.newQuestion.max_value)) {
        this.errors.max_value = 'Введите оценку от 1 до 10';
      }

      if (Object.values(this.errors).some(e => e)) return;

      fetch('/api/questions/add', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify(this.newQuestion)
      }).then(() => {
        this.newQuestion = { text: '', max_value: '' };
        this.fetchQuestions();
      });
    },
    validateScore(obj) {
      const val = parseInt(obj.max_value);
      if (isNaN(val)) {
        obj.max_value = '';
      } else if (val < 1) {
        obj.max_value = 1;
      } else if (val > 10) {
        obj.max_value = 10;
      }
    },
    onlyDigits(event) {
      const char = String.fromCharCode(event.keyCode);
      if (!/[0-9]/.test(char)) {
        event.preventDefault();
      }
    }
  }
};
</script>
  
<style scoped src="@/assets/css/common.css"></style>

 <style scoped>

.question-textarea {
  width: 95%;
  resize: vertical;
  min-height: 60px;
  padding: 6px;
  border: 1px solid #ccc;
  font-size: 0.95rem;
  border-radius: 6px;
}

.form-row {
  display: flex;
  width: 100%;
  gap: 10px;
  align-items: center;
}

.score-input {
  flex: 1;
  padding: 6px;
  border: 1px solid #ccc;
  border-radius: 6px;
  max-width: 100px;
}

</style>
<template>
  <div class="common-container">
    <div class="header">
      <img class="back-icon" src="@/assets/img/windy.png" @click="goBack" alt="Назад" />
      <h1>Конструктор опросов</h1>
    </div>

    <h3>Список чеклистов и опросов</h3>

    <Pagination
        :page="page"
        :totalPages="totalPages"
        :searchQuery="searchQueryPolls"
        @update:page="page = $event"
        @update:searchQuery="searchQueryPolls = $event"
        />

    <div class="table-wrapper">
      <table>
        <thead>
          <tr>
            <th>Выбрать</th>
            <th>Чеклист</th>
            <th>Вопрос</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="entry in paginatedPolls" :key="entry.id">
            <td><input type="checkbox" v-model="selected" :value="entry.id" /></td>
            <td>{{ entry.checklist_name }}</td>
            <td>{{ entry.question_text }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="actions">
      <button class="delete" @click.prevent="deletePolls">Удалить</button>
    </div>

    <h3>Добавить вопросы к чеклисту</h3>
    <form class="add-poll-form" @submit.prevent="addPoll">
      <div class="form-group">
        <select id="checklist-select" v-model="selectedChecklist">
          <option disabled value="">Выберите чеклист</option>
          <option v-for="checklist in checklists" :key="checklist.id" :value="checklist.id">{{ checklist.checklist_name }}</option>
        </select>
        <small v-if="errors.checklist" class="error-message">{{ errors.checklist }}</small>
      </div>

      <Pagination
        :page="questionPage"
        :totalPages="questionTotalPages"
        :searchQuery="searchQueryQuestions"
        @update:page="questionPage = $event"
        @update:searchQuery="searchQueryQuestions = $event"
        />

      <div class="questions-table">
        <table>
          <thead>
            <tr>
              <th>Выбрать</th>
              <th>Текст вопроса</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="question in paginatedQuestions" :key="question.id">
              <td><input type="checkbox" v-model="selectedQuestions" :value="question.id" /></td>
              <td>{{ question.text }}</td>
            </tr>
          </tbody>
        </table>
        <small v-if="errors.questions" class="error-message">{{ errors.questions }}</small>
      </div>

      <div class="add-button-wrapper">
        <button type="submit">Добавить</button>
      </div>
    </form>
  </div>
</template>

<script>
import Pagination from './Pagination.vue';

export default {
  components: { Pagination },
  data() {
    return {
      polls: [],
      selected: [],
      page: 1,
      pageSize: 5,
      checklists: [],
      questions: [],
      selectedChecklist: '',
      selectedQuestions: [], 
      questionPage: 1,
      questionPageSize: 5,
      searchQueryPolls: '',
      searchQueryQuestions: '',
      errors: {
        checklist: '',
        questions: ''
      }
    };
  },
  computed: {
    filteredPolls() {
        return this.polls.filter(p =>
        p.checklist_name.toLowerCase().includes(this.searchQueryPolls.toLowerCase()) ||
        p.question_text.toLowerCase().includes(this.searchQueryPolls.toLowerCase())
        );
    },
    paginatedPolls() {
        const start = (this.page - 1) * this.pageSize;
        return this.filteredPolls.slice(start, start + this.pageSize);
    },
    totalPages() {
        return Math.ceil(this.filteredPolls.length / this.pageSize);
    },
    filteredQuestions() {
        return this.questions.filter(q =>
        q.text.toLowerCase().includes(this.searchQueryQuestions.toLowerCase())
        );
    },
    paginatedQuestions() {
        const start = (this.questionPage - 1) * this.questionPageSize;
        return this.filteredQuestions.slice(start, start + this.questionPageSize);
    },
    questionTotalPages() {
        return Math.ceil(this.filteredQuestions.length / this.questionPageSize);
    }
  }, 
  mounted() {
    this.fetchPolls();
    this.fetchChecklists();
    this.fetchQuestions();
  },
  methods: {
    goBack() {
      this.$router.push('/constructor');
    },
    fetchPolls() {
      fetch('/api/polls', { credentials: 'include' })
        .then(res => res.json())
        .then(data => this.polls = data);
    },
    fetchChecklists() {
      fetch('/api/checklists', { credentials: 'include' })
        .then(res => res.json())
        .then(data => this.checklists = data);
    },
    fetchQuestions() {
      fetch('/api/questions', { credentials: 'include' })
        .then(res => res.json())
        .then(data => this.questions = data);
    },
    deletePolls() {
      fetch('/api/polls/delete', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify(this.selected)
      }).then(() => {
        this.selected = [];
        this.fetchPolls();
      });
    },
    addPoll() {
      this.errors = { checklist: '', questions: '' };

      if (!this.selectedChecklist) {
        this.errors.checklist = 'Выберите чеклист';
      }

      if (this.selectedQuestions.length === 0) {
        this.errors.questions = 'Выберите хотя бы один вопрос';
      }

      if (this.errors.checklist || this.errors.questions) return;

      fetch('/api/polls/add', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({
          checklist_id: this.selectedChecklist,
          question_ids: this.selectedQuestions
        })
      })
        .then(res => res.json())
        .then(data => {
          this.selectedChecklist = '';
          this.selectedQuestions = [];
          this.fetchPolls();

          if (data.skipped?.length) {
            const skippedTexts = this.questions
              .filter(q => data.skipped.includes(q.id))
              .map(q => `— ${q.text}`)
              .join('\n');

            alert(`Следующие вопросы уже прикреплены к чеклисту и были пропущены:\n\n${skippedTexts}`);
          }
        })
        .catch(err => {
          console.error(err);
          alert('Произошла ошибка при добавлении');
        });
    }
  }
};
</script>

<style scoped src="@/assets/css/common.css"></style>


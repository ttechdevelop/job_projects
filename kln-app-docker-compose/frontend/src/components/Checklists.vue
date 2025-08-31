<template>
  <div class="common-container">
    <div class="header">
      <img class="back-icon" src="@/assets/img/windy.png" @click="goBack" alt="Назад" />
      <h1>Редактор Чеклистов</h1>
    </div>

    <h3>Список чеклистов</h3>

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
            <th>Чеклист</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="checklist in paginatedChecklists" :key="checklist.id">
            <td><input type="checkbox" v-model="selected" :value="checklist.id" /></td>
            <td><input v-model="checklist.checklist_name" class="table-text-input" /></td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="actions">
      <button class="edit" @click.prevent="updateChecklists">Редактировать</button>
      <button class="delete" @click.prevent="deleteChecklists">Удалить</button>
    </div>

    <h3>Добавить чеклист</h3>
    <form class="add-form" @submit.prevent="addChecklist">
      <input v-model="newChecklist" placeholder="Название чеклиста" />
      <button type="submit">Добавить</button>
    </form>
    <small v-if="errors.newChecklist" class="error-message">{{ errors.newChecklist }}</small>
  </div>
</template>

<script>
import Pagination from './Pagination.vue';

export default {
  components: { Pagination },
  data() {
    return {
      checklists: [],
      selected: [],
      newChecklist: '',
      page: 1,
      pageSize: 5,
      searchQuery: '',
      errors: {
        newChecklist: ''
      }
    };
  },
  computed: {
      filteredChecklists() {
          return this.checklists.filter(c =>
          c.checklist_name.toLowerCase().includes(this.searchQuery.toLowerCase())
          );
      },
      paginatedChecklists() {
          const start = (this.page - 1) * this.pageSize;
          return this.filteredChecklists.slice(start, start + this.pageSize);
      },
      totalPages() {
          return Math.ceil(this.filteredChecklists.length / this.pageSize);
      }
  },
  mounted() {
    this.fetchChecklists();
  },
  methods: {
    goBack() {
      this.$router.push('/constructor');
    },
    fetchChecklists() {
      fetch('/api/checklists', { credentials: 'include' })
        .then(res => res.json())
        .then(data => this.checklists = data);
    },
    updateChecklists() {
      const updated = this.checklists.filter(c => this.selected.includes(c.id));

      fetch('/api/checklists/update', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify(updated)
      })
        .then(async res => {
          const data = await res.json();
          if (!res.ok) {
            alert(data.errors?.join('\n') || 'Ошибка при обновлении');
            return;
          }
          this.selected = [];
          this.fetchChecklists();
        })
        .catch(() => {
          alert('Произошла ошибка при обновлении чеклистов');
        });
    },
    deleteChecklists() {
      fetch('/api/checklists/delete', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify(this.selected)
      }).then(() => {
        this.selected = [];
        this.fetchChecklists();
      });
    },
    addChecklist() {
      this.errors.newChecklist = '';

      if (!this.newChecklist.trim()) {
        this.errors.newChecklist = 'Название не может быть пустым';
        return;
      }

      fetch('/api/checklists/add', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({ name: this.newChecklist })
      })
        .then(async res => {
          const data = await res.json();

          if (!res.ok) {
            this.errors.newChecklist = data.message || 'Ошибка при добавлении чеклиста';
            return;
          }

          this.newChecklist = '';
          this.errors.newChecklist = '';
          this.fetchChecklists();
        })
        .catch(() => {
          this.errors.newChecklist = 'Произошла ошибка при добавлении чеклиста';
        });
    }
  }
};
</script>

<style scoped src="@/assets/css/common.css"></style>
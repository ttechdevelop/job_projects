<template>
  <div class="pagination-wrapper">
    <div class="search">
      <input type="text" v-model="searchQueryLocal" @input="onSearch" placeholder="Поиск..." />
    </div>
    <div class="pagination">
      <button :disabled="page === 1" @click="$emit('update:page', page - 1)">&laquo;</button>

      <button v-if="page > 2" @click="$emit('update:page', 1)">1</button>
      <span v-if="page > 3">...</span>

      <button
        v-for="p in middlePages"
        :key="p"
        :class="{ active: p === page }"
        @click="$emit('update:page', p)"
      >{{ p }}</button>

      <span v-if="page < totalPages - 2">...</span>
      <button v-if="page < totalPages - 1" @click="$emit('update:page', totalPages)">{{ totalPages }}</button>

      <button :disabled="page === totalPages" @click="$emit('update:page', page + 1)">&raquo;</button>
    </div>
  </div>
</template>

<script>
export default {
  props: {
    page: { type: Number, required: true },
    totalPages: { type: Number, required: true },
    searchQuery: { type: String, default: '' },
  },
  emits: ['update:page', 'update:searchQuery'],
  data() {
    return {
      searchQueryLocal: this.searchQuery
    };
  },
  computed: {
    middlePages() {
      const pages = [];
      for (let i = Math.max(1, this.page - 1); i <= Math.min(this.totalPages, this.page + 1); i++) {
        pages.push(i);
      }
      return pages;
    }
  },
  methods: {
    onSearch() {
      this.$emit('update:searchQuery', this.searchQueryLocal);
    }
  },
  watch: {
    searchQuery(newVal) {
      this.searchQueryLocal = newVal;
    }
  }
};
</script>

<style scoped>
.pagination-wrapper {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 20px;
  margin-bottom: 15px;
}

.search input {
  padding: 6px 12px;
  border-radius: 5px;
  border: 1px solid #ccc;
  min-width: 200px;
  font-size: 14px;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}

.pagination button {
  background: #3498db;
  border: none;
  color: white;
  padding: 6px 10px;
  border-radius: 5px;
  cursor: pointer;
  transition: background 0.2s;
}

.pagination button.active,
.pagination button:hover {
  background: #2980b9;
}

.pagination button:disabled {
  background: #bdc3c7;
  cursor: not-allowed;
}
</style>
<template>
    <div class="common-container">
      <div class="header">
        <img class="back-icon" src="@/assets/img/windy.png" @click="goBack" alt="Назад" />
        <h1>Официанты</h1>
      </div>
  
      <h3>Список официантов</h3>
  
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
              <th>Официант</th>
              <th>Ресторан</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="entry in paginatedAccess" :key="entry.id">
              <td><input type="checkbox" v-model="selected" :value="entry.id" /></td>
              <td>{{ entry.user }}</td>
              <td>
                <select v-model="entry.restaurant">
                  <option v-for="r in restaurants" :key="r.id" :value="r.id">{{ r.name }}</option>
                </select>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
  
      <div class="actions">
        <button class="edit" @click.prevent="updateAccess">Редактировать</button>
        <button class="delete" @click.prevent="deleteAccess">Удалить</button>
      </div>
  
      <h3>Добавить официанта</h3>
      <form class="add-form" @submit.prevent="addAccess">
        <div class="form-group">
          <select v-model="selectedRestaurant">
            <option disabled value="">Выберите ресторан</option>
            <option v-for="r in restaurants" :key="r.id" :value="r.id">{{ r.name }}</option>
          </select>
          <small v-if="errors.restaurant" class="error-message">{{ errors.restaurant }}</small>
        </div>
  
        <Pagination
          :page="waiterPage"
          :totalPages="waiterTotalPages"
          :searchQuery="waiterSearch"
          @update:page="waiterPage = $event"
          @update:searchQuery="waiterSearch = $event"
        />
  
        <div class="table-wrapper">
          <table>
            <thead>
              <tr>
                <th>Выбрать</th>
                <th>Имя официанта</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="waiter in paginatedWaiters" :key="waiter.id">
                <td><input type="checkbox" v-model="selectedWaiters" :value="waiter.id" /></td>
                <td>{{ waiter.russian_name }}</td>
              </tr>
            </tbody>
          </table>
          <small v-if="errors.waiters" class="error-message">{{ errors.waiters }}</small>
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
        accessList: [],
        selected: [],
        page: 1,
        pageSize: 5,
        restaurants: [],
        selectedRestaurant: '',
        searchQuery: '',
        waiters: [],
        selectedWaiters: [],
        waiterPage: 1,
        waiterPageSize: 10,
        waiterSearch: '',
        errors: {
          restaurant: '',
          waiters: ''
        }
      };
    },
    computed: {
      filteredAccess() {
        return this.accessList.filter(entry =>
          entry.user.toLowerCase().includes(this.searchQuery.toLowerCase()) ||
          this.getRestaurantName(entry.restaurant).toLowerCase().includes(this.searchQuery.toLowerCase())
        );
      },
      paginatedAccess() {
        const start = (this.page - 1) * this.pageSize;
        return this.filteredAccess.slice(start, start + this.pageSize);
      },
      totalPages() {
        return Math.ceil(this.filteredAccess.length / this.pageSize);
      },
      filteredWaiters() {
        return this.waiters.filter(w =>
          w.russian_name.toLowerCase().includes(this.waiterSearch.toLowerCase())
        );
      },
      paginatedWaiters() {
        const start = (this.waiterPage - 1) * this.waiterPageSize;
        return this.filteredWaiters.slice(start, start + this.waiterPageSize);
      },
      waiterTotalPages() {
        return Math.ceil(this.filteredWaiters.length / this.waiterPageSize);
      }
    },
    mounted() {
      this.fetchRestaurants().then(() => this.fetchAccess());
      this.fetchWaiters();
    },
    methods: {
      goBack() {
        this.$router.push('/settings');
      },
      async fetchRestaurants() {
        const res = await fetch('/api/restaurants', { credentials: 'include' });
        this.restaurants = await res.json();
      },
      fetchAccess() {
        fetch('/api/access/waiter', { credentials: 'include' })
          .then(res => res.json())
          .then(data => {
            this.accessList = data.map(entry => {
              const match = this.restaurants.find(r => r.name === entry.restaurant);
              return {
                id: entry.id,
                user: entry.user,
                restaurant: match ? match.id : ''
              };
            });
          });
      },
      fetchWaiters() {
        fetch('/api/users?role=waiter', { credentials: 'include' })
          .then(res => res.json())
          .then(data => this.waiters = data);
      },
      updateAccess() {
        const updated = this.accessList
          .filter(entry => this.selected.includes(entry.id))
          .map(entry => ({ id: entry.id, restaurant: entry.restaurant }));

        if (!updated.length) {
          this.fetchAccess();
          return;
        }

        fetch('/api/access/update', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          credentials: 'include',
          body: JSON.stringify(updated)
        })
          .then(async res => {
            const data = await res.json();

            if (!res.ok) {
              alert(data.msg || 'Ошибка при обновлении');
              return;
            }

            this.selected = [];
            this.fetchAccess();
          })
          .catch(err => {
            console.error(err);
            alert('Произошла ошибка при обновлении');
          });
      },
      deleteAccess() {
        fetch('/api/access/delete', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          credentials: 'include',
          body: JSON.stringify(this.selected)
        }).then(() => {
          this.selected = [];
          this.fetchAccess();
        });
      },
      addAccess() {
        this.errors = { restaurant: '', waiters: '' };

        if (!this.selectedRestaurant) {
          this.errors.restaurant = 'Выберите ресторан';
        }

        if (this.selectedWaiters.length === 0) {
          this.errors.waiters = 'Выберите хотя бы одного официанта';
        }

        if (this.errors.restaurant || this.errors.waiters) return;

        const payload = this.selectedWaiters.map(id => ({
          user_id: id,
          restaurant_id: this.selectedRestaurant
        }));

        fetch('/api/access/add', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          credentials: 'include',
          body: JSON.stringify(payload)
        })
          .then(res => res.json())
          .then(data => {
            this.selectedRestaurant = '';
            this.selectedWaiters = [];
            this.fetchAccess();

            if (data.skipped?.length) {
              const skippedList = data.skipped.map(e => `${e.user} — ${e.restaurant}`).join('\n');
              alert(`Следующие связи уже существуют и не были добавлены:\n\n${skippedList}`);
            }
          })
          .catch(err => {
            console.error(err);
            alert('Произошла ошибка при добавлении');
          });
      },
      getRestaurantName(id) {
        const r = this.restaurants.find(r => r.id === id);
        return r ? r.name : '';
      }
    }
  };
  </script>
  
<style scoped src="@/assets/css/common.css"></style>

<style scoped>

.add-form {
  flex-direction: column;
}

select {
  font-size: 15px;
}
</style>
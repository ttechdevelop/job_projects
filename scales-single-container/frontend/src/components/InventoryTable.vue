<template>
    <div class="inventory-container">
        <div class="b-logout"><button @click="logout" class="logout-btn">Выйти</button></div>
        <h2>Остатки</h2>
  
        <div class="filters">
            <div class="refresh-wrapper">
                <div v-if="loading" class="spinner-inline"></div>
                <button @click="updateInventory" class="refresh-btn">Обновить остатки</button>
            </div>
            <label>Остатки на дату:</label>
            <input type="date" v-model="selectedDate" class="date-picker">
            
    
            <div class="checkbox-group">
                <label><input type="checkbox" v-model="includeNoOperations"> Включить товары, по которым не было операций</label>
                <label><input type="checkbox" v-model="excludeWithOperations"> Исключить товары, по которым были операции</label>
                <label><input type="checkbox" v-model="useBaseUnits"> Выводить отчет в базовых единицах</label>
            </div>
    
            <div class="radio-group">
                <label><input type="radio" value="any" v-model="quantityFilter"> Любое количество</label>
                <label><input type="radio" value="greater" v-model="quantityFilter"> Количество > 0</label>
                <label><input type="radio" value="zero" v-model="quantityFilter"> Количество = 0</label>
            </div>
    
            <div class="export-buttons">
                <button @click="exportToScale">Экспорт для весов</button>
                <button @click="exportToXLS">Экспорт в xls</button>
            </div>
        </div>
  
        <div class="table-container">
            <Pagination
            :currentPage="currentPage"
            :totalPages="totalPages"
            @next="nextPage"
            @prev="prevPage"
            @go="goToPage"
            />


            <table class="inventory-table">
            <thead>
                <tr>
                <th>#</th>
                <th>Код</th>
                <th>Название</th>
                <th>Количество</th>
                <th>Ед. измерения</th>
                <th>Сумма</th>
                <th>Усл. хранения</th>
                <th>Мин. запас</th>
                </tr>
            </thead>
            <tbody>
                <tr v-for="(item, index) in paginatedData" :key="item.id" :class="{ odd: index % 2 !== 0 }">
                <td>{{ index + 1 + (currentPage - 1) * itemsPerPage }}</td>
                <td>{{ item.code }}</td>
                <td>{{ item.name }}</td>
                <td>{{ item.quantity }}</td>
                <td>{{ item.unit }}</td>
                <td>{{ item.total }}</td>
                <td>{{ item.storage }}</td>
                <td>{{ item.min_stock }}</td>
                </tr>
            </tbody>
            </table>
        </div>
  
        <Pagination
        :currentPage="currentPage"
        :totalPages="totalPages"
        @next="nextPage"
        @prev="prevPage"
        @go="goToPage"
        />
    </div>
</template>
  
<script>
import Pagination from './Pagination.vue'

export default {
    components: { Pagination },
    data() {
        return {
            selectedDate: new Date().toISOString().split("T")[0],
            includeNoOperations: true,
            excludeWithOperations: true,
            useBaseUnits: false,
            quantityFilter: "any",
            itemsPerPage: 100,
            currentPage: 1,
            inventoryData: [],
            loading: false,
        };
    },
    computed: {
        totalPages() {
            return Math.ceil(this.inventoryData.length / this.itemsPerPage);
        },
        paginatedData() {
            const start = (this.currentPage - 1) * this.itemsPerPage;
            return this.inventoryData.slice(start, start + this.itemsPerPage);
        }
    },
    methods: {
        async fetchData() {
            this.loading = true;
            try {
                const response = await fetch("/api/inventory");
                this.inventoryData = await response.json();
            } catch (error) {
                console.error("Ошибка загрузки данных:", error);
            } finally {
                this.loading = false;
            }
        },
        async updateInventory() {
            this.loading = true;
            try {
                const response = await fetch("/api/inventory/update", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        date: this.selectedDate,
                        goodsFlags: this.getGoodsFlags(),
                        quantityFilter: this.getQuantityFilter()
                    })
                });

                const data = await response.json();
                if (!response.ok) {
                    alert('По заданным фильтрам данные отсутствует. Измените параметры поиска' || "Ошибка обновления данных"); // Всплывающее уведомление
                    return;
                }
                this.currentPage = 1;
                this.fetchData(); // Перезагрузка данных после обновления
            } catch (error) {
                console.error("Ошибка обновления данных:", error);
            } finally {
                this.loading = false;
            }
        },
        getGoodsFlags() {
            let flags = 0;
            if (this.includeNoOperations) flags |= 1; // 1 - Включить товары, по кот. не было операций
            if (this.excludeWithOperations) flags |= 2; // 2 - Исключить товары, по кот. были операции
            if (this.useBaseUnits) flags |= 4; // 4 - Выводить отчет в базовых единицах
            return flags;
        },
        getQuantityFilter() {
            if (this.quantityFilter === "greater") return 1;
            if (this.quantityFilter === "zero") return 2;
            return 0; // По умолчанию "Любое количество"
        },
        async downloadFile(apiUrl, filename) {
            try {
                const response = await fetch(apiUrl);
                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);

                const link = document.createElement("a");
                link.href = url;
                link.download = filename;
                link.click();

                window.URL.revokeObjectURL(url);
            } catch (error) {
                console.error("Ошибка загрузки файла:", error);
            }
        },
        exportToScale() {
            this.downloadFile("/api/export/txt", "inventory_export.txt");
        },
        exportToXLS() {
            this.downloadFile("/api/export/xls", "inventory_export.xlsx");
        },
        logout() {
            localStorage.removeItem('authenticated');
            this.$router.push('/login');
        },
        nextPage() {
            if (this.currentPage < this.totalPages) this.currentPage++;
        },
        prevPage() {
            if (this.currentPage > 1) this.currentPage--;
        },
        goToPage(page) {
            this.currentPage = page;
        }
    },
    mounted() {
        this.fetchData(); // Загружаем данные при старте страницы
    }
};
</script>
  
<style scoped>
.b-logout {
    display: flex;
    justify-content: end;
}

.inventory-container {
    width: 100%;
    padding: 20px;
    max-width: 95%;
}
  
.filters {
    display: flex;
    flex-wrap: wrap;
    gap: 15px;
    align-items: center;
    padding-bottom: 15px;
}

.date-picker {
    border: 1px solid #ccc;
    padding: 5px 10px;
    border-radius: 4px;
    font-size: 14px;
    outline: none;
    transition: 0.2s ease-in-out;
    cursor: pointer;
}

.date-picker:hover {
    border-color: #007bff;
}

.date-picker:focus {
    border-color: #0056b3;
    box-shadow: 0 0 4px rgba(0, 91, 187, 0.5);
}
  
.checkbox-group, .radio-group {
    display: flex;
    gap: 10px;
}
  
.export-buttons {
    display: flex;
    gap: 10px;
}
  
.table-container {
    overflow-x: auto;
}
  
.inventory-table {
    width: 100%;
    border-collapse: collapse;
}
  
.inventory-table th, .inventory-table td {
    border: 1px solid #ddd;
    padding: 10px;
    text-align: left;
}
  
.inventory-table th {
    background-color: #f4f4f4;
}
  
.inventory-table tr.odd {
    background-color: #f9f9f9;
}

.refresh-wrapper {
    display: flex;
    align-items: center;
    gap: 10px;
}

.spinner-inline {
    width: 20px;
    height: 20px;
    border: 3px solid #ccc;
    border-top: 3px solid #007bff;
    border-radius: 50%;
    animation: spin 1s linear infinite;
}

@keyframes spin {
    to {
        transform: rotate(360deg);
    }
}
</style>
  
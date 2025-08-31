<template>
    <div class="inventory-container">
        <h2>Остатки</h2>
  
        <div class="filters">
            <button @click="updateInventory" class="refresh-btn">Обновить остатки</button>
            <label>Остатки на дату:</label>
            <input type="date" v-model="selectedDate" class="date-picker">
    
            <div class="checkbox-group">
                <label><input type="checkbox" v-model="includeNoOperations"> Включить товары, по кот. не было операций</label>
                <label><input type="checkbox" v-model="excludeWithOperations"> Исключить товары, по кот. были операции</label>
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
  
        <div class="pagination">
            <button @click="prevPage" :disabled="currentPage === 1">«</button>

            <button v-if="currentPage > 2" @click="currentPage = 1">1</button>
            <span v-if="currentPage > 3">...</span>

            <button v-if="currentPage > 1" @click="prevPage">{{ currentPage - 1 }}</button>
            <button class="active">{{ currentPage }}</button>
            <button v-if="currentPage < totalPages" @click="nextPage">{{ currentPage + 1 }}</button>

            <span v-if="currentPage < totalPages - 2">...</span>
            <button v-if="currentPage < totalPages - 1" @click="currentPage = totalPages">{{ totalPages }}</button>

            <button @click="nextPage" :disabled="currentPage >= totalPages">»</button>

            <!-- Поле ввода страницы и кнопка -->
            <div class="page-input">
                <input type="number" v-model.number="inputPage" @keyup.enter="goToPage" min="1" :max="totalPages" placeholder="№">
                <button @click="goToPage">Перейти</button>
            </div>
        </div>
    </div>
</template>
  
<script>
export default {
    data() {
        return {
            selectedDate: new Date().toISOString().split("T")[0],
            includeNoOperations: true,
            excludeWithOperations: true,
            useBaseUnits: false,
            quantityFilter: "any",
            itemsPerPage: 100,
            currentPage: 1,
            inputPage: "",
            inventoryData: [],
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
            try {
                const response = await fetch("/api/inventory");
                this.inventoryData = await response.json();
            } catch (error) {
                console.error("Ошибка загрузки данных:", error);
            }
        },
        async updateInventory() {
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
                this.fetchData(); // Перезагрузка данных после обновления
            } catch (error) {
                console.error("Ошибка обновления данных:", error);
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
        nextPage() {
            if (this.currentPage < this.totalPages) this.currentPage++;
        },
        prevPage() {
            if (this.currentPage > 1) this.currentPage--;
        },
        goToPage() {
            const page = Number(this.inputPage);
            if (page >= 1 && page <= this.totalPages) {
                this.currentPage = page;
            }
            this.inputPage = ""; // Очищаем поле после перехода
        }
    },
    mounted() {
        this.fetchData(); // Загружаем данные при старте страницы
    }
};
</script>
  
<style scoped>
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
  
.pagination {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 5px;
    padding: 15px;
}

.pagination button {
    border: 1px solid #ddd;
    padding: 5px 10px;
    cursor: pointer;
    background: white;
    transition: 0.2s ease-in-out;
}

.pagination button:hover {
    background: #ddd;
}

.pagination button.active {
    background-color: #007bff;
    color: white;
}

.pagination button:disabled {
    opacity: 0.5;
    cursor: not-allowed;
}

.page-input {
    display: flex;
    align-items: center;
    gap: 5px;
    margin-left: 10px;
}

.page-input input {
    width: 50px;
    padding: 5px;
    border: 1px solid #ccc;
    border-radius: 4px;
    font-size: 14px;
    text-align: center;
    transition: 0.2s ease-in-out;
}

.page-input input:hover {
    border-color: #007bff;
}

.page-input input:focus {
    border-color: #0056b3;
    box-shadow: 0 0 4px rgba(0, 91, 187, 0.5);
    outline: none;
}

.page-input button {
    border: 1px solid #ddd;
    padding: 5px 10px;
    cursor: pointer;
    background: white;
    transition: 0.2s ease-in-out;
}

.page-input button:hover {
    background: #ddd;
}

.page-input button:active {
    background: #ccc;
}
</style>
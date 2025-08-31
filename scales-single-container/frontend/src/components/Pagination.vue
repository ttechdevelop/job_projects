<template>
    <div class="pagination">
        <button @click="$emit('prev')" :disabled="currentPage === 1">«</button>
    
        <button v-if="currentPage > 2" @click="$emit('go', 1)">1</button>
        <span v-if="currentPage > 3">...</span>
    
        <button v-if="currentPage > 1" @click="$emit('go', currentPage - 1)">
            {{ currentPage - 1 }}
        </button>
    
        <button class="active" @click="$emit('go', currentPage)">{{ currentPage }}</button>
    
        <button v-if="currentPage < totalPages" @click="$emit('go', currentPage + 1)">
            {{ currentPage + 1 }}
        </button>
    
        <span v-if="currentPage < totalPages - 2">...</span>
        <button v-if="currentPage < totalPages - 1" @click="$emit('go', totalPages)">
            {{ totalPages }}
        </button>
  
        <button @click="$emit('next')" :disabled="currentPage >= totalPages">»</button>
  
        <div class="page-input">
            <input
            type="number"
            v-model.number="inputPage"
            @keyup.enter="submitPage"
            :min="1"
            :max="totalPages"
            placeholder="№"
            />
            <button @click="submitPage">Перейти</button>
        </div>
    </div>
</template>
  
<script>
    export default {
        props: {
            currentPage: Number,
            totalPages: Number
        },
        data() {
            return {
                inputPage: ""
            };
        },
        methods: {
            submitPage() {
                const page = Number(this.inputPage);
                if (page >= 1 && page <= this.totalPages) {
                    this.$emit("go", page);
                }
                this.inputPage = "";
            }
        }
    };
</script>
  
<style scoped>
.pagination {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 5px;
    padding: 15px;
    flex-wrap: wrap;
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
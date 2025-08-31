<template>
  <div class="login-page">
    <form  @submit.prevent="login" class="login-form">
      <h2>Вход в систему</h2>
      <input type="email" v-model="username" placeholder="Email" />
      <input type="password" v-model="password" placeholder="Пароль" />
      <button type="submit">Войти</button>
      <p class="error-message" v-if="error">{{ error }}</p>
    </form>
  </div>
</template>

<script>
export default {
  data() {
    return {
      username: "",
      password: "",
      error: "",
      appElement: document.getElementById("app")
    };
  },
  methods: {
    async login() {
      try {
        const res = await fetch("/api/login", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ username: this.username, password: this.password })
        });

        const data = await res.json();
        if (!res.ok) throw new Error(data.error);

        localStorage.setItem("authenticated", "true");
        this.$router.push("/inventory");
      } catch (err) {
        this.error = err.message;
      }
    }
  },
  mounted() {
    document.body.style.overflow = "hidden";
    this.appElement.style.padding = "0px";
  },
  beforeUnmount() {
    document.body.style.overflow = "";
    this.appElement.style.padding = "2rem";
  }
};
</script>

<style scoped>
.login-page {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
}

.login-form {
  background: white;
  padding: 40px 30px;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  width: 320px;
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.login-form h2 {
  margin: 0;
  text-align: center;
  color: #333;
}

.login-form input {
  padding: 10px;
  border: 1px solid #ccc;
  border-radius: 4px;
  font-size: 15px;
  outline: none;
  transition: border 0.2s;
}

.login-form input:focus {
  border-color: #007bff;
  box-shadow: 0 0 4px rgba(0, 123, 255, 0.4);
}

.login-form button {
  padding: 10px;
  background: #007bff;
  color: white;
  font-size: 15px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: background 0.3s ease;
}

.login-form button:hover {
  background: #0056b3;
}

.error-message {
  color: red;
  font-size: 14px;
  text-align: center;
}
</style>
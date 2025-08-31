<template>
    <div class="login-page">
      <form class="decor" @submit.prevent="login">
        <div class="form-left-decoration"></div>
        <div class="form-right-decoration"></div>
        <div class="circle"></div>
        <div class="form-inner">
          <h3>Чеклисты GoodCity</h3>
          <input type="text" v-model="username" placeholder="Имя пользователя:" />
          <input type="password" v-model="password" placeholder="Пароль:" />
          <input type="submit" value="Войти" />
          <p v-if="error" class="error">{{ error }}</p>
        </div>
      </form>
    </div>
</template>
  
<script>
  export default {
    data() {
      return {
        username: '',
        password: '',
        error: null
      };
    },
    methods: {
      async login() {
        const res = await fetch('/api/login', {
          method: 'POST',
          credentials: 'include',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            username: this.username,
            password: this.password
          })
        });
  
        if (res.ok) {
          this.$router.push('/dashboard');
        } else {
          const data = await res.json();
          this.error = data.msg;
        }
      }
    },
    mounted() {
      document.body.style.overflow = 'hidden';
    },
    unmounted() {
      document.body.style.overflow = '';
    }
  };
</script>
  
<style scoped>
  * {
    box-sizing: border-box;
  }
  
  .login-page {
    background: #ffbc94;
    height: 100vh;
    display: flex;
    justify-content: center;
    align-items: flex-start;
    padding-top: 50px;
  }
  
  .decor {
    position: relative;
    max-width: 350px;
    width: 100%;
    margin: 0 auto;
    background: white;
    border-radius: 30px;
  }
  
  .form-left-decoration,
  .form-right-decoration {
    position: absolute;
    width: 50px;
    height: 20px;
    background: #ffbc94;
    border-radius: 20px;
  }
  
  .form-left-decoration {
    bottom: 60px;
    left: -30px;
  }
  
  .form-right-decoration {
    top: 60px;
    right: -30px;
  }
  
  .form-left-decoration:before,
  .form-left-decoration:after,
  .form-right-decoration:before,
  .form-right-decoration:after {
    content: "";
    position: absolute;
    width: 50px;
    height: 20px;
    border-radius: 30px;
    background: white;
  }
  
  .form-left-decoration:before {
    top: -20px;
  }
  
  .form-left-decoration:after {
    top: 20px;
    left: 10px;
  }
  
  .form-right-decoration:before {
    top: -20px;
    right: 0;
  }
  
  .form-right-decoration:after {
    top: 20px;
    right: 10px;
  }
  
  .circle {
    position: absolute;
    bottom: 80px;
    left: -55px;
    width: 20px;
    height: 20px;
    border-radius: 50%;
    background: white;
  }
  
  .form-inner {
    padding: 50px;
  }
  
  .form-inner h3 {
    margin-top: 0;
    font-family: 'Roboto', sans-serif;
    font-weight: 500;
    font-size: 24px;
    color: #707981;
  }
  
  .form-inner input {
    display: block;
    width: 100%;
    padding: 0 20px;
    margin-bottom: 10px;
    background: #E9EFF6;
    line-height: 40px;
    border: none;
    border-radius: 20px;
    font-family: 'Roboto', sans-serif;
    font-size: 14px;
  }
  
  .form-inner input[type="submit"] {
    margin-top: 30px;
    background: #f69a73;
    border-bottom: 4px solid #d87d56;
    color: white;
    font-size: 14px;
    cursor: pointer;
  }
  
  .error {
    color: red;
    font-size: 13px;
    margin-top: 10px;
  }

  p {
    text-align: center;
  }
</style>
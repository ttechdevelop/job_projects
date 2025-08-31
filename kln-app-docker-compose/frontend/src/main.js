import { createApp } from 'vue'
import App from './App.vue'
import router from './router'


createApp(App).use(router).mount('#app')

router.beforeEach(async (to, from, next) => {
    if (!to.meta.requiresAuth) {
      return next();
    }
  
    try {
      const res = await fetch('/api/user', { credentials: 'include' });
  
      if (!res.ok) {
        return next('/login');
      }
  
      const user = await res.json();
  
      if (to.meta.roles && !to.meta.roles.includes(user.role)) {
        return next('/dashboard'); 
      }
  
      next();
    } catch (err) {
      next('/login');
    }
});
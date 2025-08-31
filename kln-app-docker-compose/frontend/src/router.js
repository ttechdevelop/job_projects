import { createRouter, createWebHistory } from 'vue-router'
import Login from './components/Login.vue'
import Dashboard from './components/Dashboard.vue'
import Settings from './components/Settings.vue'
import Constructor from './components/Constructor.vue'
import Restaurants from './components/Restaurants.vue'
import ManagerAccess from './components/ManagerAccess.vue'
import Questions from './components/Questions.vue'
import Checklists from './components/Checklists.vue'
import PollsConstructor from './components/PollsConstructor.vue'
import WaiterAccess from './components/WaiterAccess.vue'
import Users from './components/Users.vue'
import Results from './components/Results.vue'
import Export from './components/Export.vue'
import Reports from './components/Reports.vue'
import Histogram from './components/Histogram.vue'
import UpdateResults from './components/UpdateResults.vue'


const routes = [
  { path: '/', redirect: () => '/login' },
  { path: '/login', component: Login }, 
  { path: '/dashboard', component: Dashboard, meta: { requiresAuth: true, roles: ['2', '3'] }  },
  { path: '/settings', component: Settings, meta: { requiresAuth: true, roles: ['2', '3'] }  },
  { path: '/settings/restaurants', component: Restaurants, meta: { requiresAuth: true, roles: ['2'] }  },
  { path: '/settings/access-manager', component: ManagerAccess, meta: { requiresAuth: true, roles: ['2'] }  },
  { path: '/settings/access-waiter', component: WaiterAccess, meta: { requiresAuth: true, roles: ['2', '3'] }  },
  { path: '/settings/users', component: Users, meta: { requiresAuth: true, roles: ['2', '3'] } },
  { path: '/constructor', component: Constructor, meta: { requiresAuth: true, roles: ['2'] }  },
  { path: '/constructor/questions', component: Questions, meta: { requiresAuth: true, roles: ['2'] }  },
  { path: '/constructor/checklists', component: Checklists, meta: { requiresAuth: true, roles: ['2'] }  },
  { path: '/constructor/polls-constructor', component: PollsConstructor, meta: { requiresAuth: true, roles: ['2'] }  },
  { path: '/results', component: Results, meta: { requiresAuth: true, roles: ['2', '3'] }  },
  { path: '/results/export', component: Export, meta: { requiresAuth: true, roles: ['2', '3'] }  },
  { path: '/results/reports', component: Reports, meta: { requiresAuth: true, roles: ['2', '3'] } },
  { path: '/results/histogram', component: Histogram, meta: { requiresAuth: true, roles: ['2', '3'] } },
  { path: '/results/update-results', component: UpdateResults, meta: { requiresAuth: true, roles: ['2'] } },
]

export default createRouter({
  history: createWebHistory(),
  routes
})
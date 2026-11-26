import { createRouter, createWebHistory } from 'vue-router'
import Inventory from '../views/Inventory.vue'
import Finance from '../views/Finance.vue'
import Customers from '../views/Customers.vue'
import Unsettled from '../views/Unsettled.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      redirect: '/inventory',
    },
    {
      path: '/inventory',
      name: 'inventory',
      component: Inventory,
    },
    {
      path: '/finance',
      name: 'finance',
      component: Finance,
    },
    {
      path: '/customers',
      name: 'customers',
      component: Customers,
    },
    { path: '/unsettled', name: 'unsettled', component: Unsettled },
  ],
})

export default router

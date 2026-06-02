import { createRouter, createWebHistory } from 'vue-router'
import AppLayout from '@/layouts/AppLayout.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      component: AppLayout,
      children: [
        {
          path: '',
          name: 'home',
          component: () => import('@/views/HomeView.vue')
        },
        {
          path: 'recognition',
          name: 'recognition',
          component: () => import('@/views/RealTimeRecognition.vue')
        },
        {
          path: 'enroll',
          name: 'enroll',
          component: () => import('@/views/FaceEnroll.vue')
        },
        {
          path: 'alarm',
          name: 'alarm',
          component: () => import('@/views/AlarmManagement.vue')
        },
        {
          path: 'permission',
          name: 'permission',
          component: () => import('@/views/PermissionManage.vue')
        },
        {
          path: 'report',
          name: 'report',
          component: () => import('@/views/StatisticsReport.vue')
        }
      ]
    },
    {
      path: '/:pathMatch(.*)*',
      redirect: '/'
    }
  ]
})

export default router

import { createRouter, createWebHistory } from 'vue-router'
import { watch } from 'vue'
import { useUserStore } from '@/stores/user'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    // ========== 公开路由 ==========
    {
      path: '/login',
      name: 'login',
      component: () => import('@/views/Login.vue'),
      meta: { requiresAuth: false }
    },
    {
      path: '/register',
      name: 'register',
      component: () => import('@/views/Register.vue'),
      meta: { requiresAuth: false }
    },

    // ========== 用户端路由 + 管理后台路由（统一使用 ResponsiveLayout） ==========
    {
      path: '/',
      component: () => import('@/layouts/ResponsiveLayout.vue'),
      meta: { requiresAuth: false },
      children: [
        // ========== 公开页面 ==========
        {
          path: '',
          name: 'home',
          component: () => import('@/views/mobile/Home.vue')
        },
        {
          path: 'tutorial',
          name: 'tutorial',
          component: () => import('@/views/mobile/Tutorial.vue')
        },
        // 智能成片
        {
          path: 'smart_slice',
          name: 'smart_slice',
          component: () => import('@/views/mobile/smart_slice/Index.vue')
        },
        {
          path: 'smart_slice/upload',
          name: 'smart_slice-upload',
          component: () => import('@/views/mobile/smart_slice/Upload.vue'),
          meta: { requiresAuth: true }
        },
        {
          path: 'smart_slice/recognize',
          name: 'smart_slice-recognize',
          component: () => import('@/views/mobile/smart_slice/Recognize.vue'),
          meta: { requiresAuth: true }
        },
        {
          path: 'smart_slice/queue',
          name: 'smart_slice-queue',
          component: () => import('@/views/mobile/smart_slice/Queue.vue'),
          meta: { requiresAuth: true }
        },
        // 用户页面（需登录）
        {
          path: 'gallery',
          name: 'gallery',
          component: () => import('@/views/mobile/Gallery.vue'),
          meta: { requiresAuth: true }
        },
        {
          path: 'profile',
          name: 'profile',
          component: () => import('@/views/mobile/Profile.vue'),
          meta: { requiresAuth: true }
        },
        {
          path: 'billing',
          name: 'billing',
          component: () => import('@/views/workspace/Billing.vue'),
          meta: { requiresAuth: true }
        },
        {
          path: 'gallery-pc',
          name: 'gallery-pc',
          component: () => import('@/views/workspace/Gallery.vue'),
          meta: { requiresAuth: true }
        },
        // ========== 新功能页面 ==========
        {
          path: 'workspace/smart_slice',
          name: 'smart_slice-workspace',
          component: () => import('@/views/workspace/SmartSlice.vue'),
          meta: { requiresAuth: true }
        },
        // 主厨相机（智能成片别名）
        {
          path: 'masterpiece',
          name: 'masterpiece',
          component: () => import('@/views/workspace/SmartSlice.vue'),
          meta: { requiresAuth: true }
        },
        // 智能成片插件页面
        {
          path: 'workspace/smart_slice',
          name: 'smart_slice-plugin',
          component: () => import('@/plugins/smart_slice/pages/Index.vue'),
          meta: { requiresAuth: true }
        },
        {
          path: 'smart_slice-tasks',
          name: 'smart_slice-tasks',
          component: () => import('@/views/workspace/SmartSliceTasks.vue'),
          meta: { requiresAuth: true }
        },
        // ========== 管理页面（admin）==========
        {
          path: 'dashboard',
          name: 'dashboard',
          component: () => import('@/views/admin/Dashboard.vue'),
          meta: { requiresAuth: true, requiresAdmin: true }
        },
        {
          path: 'users',
          name: 'users',
          component: () => import('@/views/admin/users/UserList.vue'),
          meta: { requiresAuth: true, requiresAdmin: true }
        },
        {
          path: 'config',
          name: 'config',
          component: () => import('@/views/admin/config/SystemConfig.vue'),
          meta: { requiresAuth: true, requiresAdmin: true }
        },
        {
          path: 'features',
          name: 'features',
          component: () => import('@/views/admin/config/FeatureConfig.vue'),
          meta: { requiresAuth: true, requiresAdmin: true }
        },
        {
          path: 'smart_slice-config',
          name: 'smart_slice-config',
          component: () => import('@/views/admin/config/SmartSliceConfig.vue'),
          meta: { requiresAuth: true, requiresAdmin: true }
        },
        {
          path: 'maintenance',
          name: 'maintenance',
          component: () => import('@/views/admin/system/Maintenance.vue'),
          meta: { requiresAuth: true, requiresAdmin: true }
        },
        {
          path: 'query',
          name: 'query',
          component: () => import('@/views/admin/query/DataQuery.vue'),
          meta: { requiresAuth: true, requiresAdmin: true }
        },
        {
          path: 'audit',
          name: 'audit',
          component: () => import('@/views/admin/audit/TaskAudit.vue'),
          meta: { requiresAuth: true, requiresAdmin: true }
        }
      ]
    },

    // ========== 兼容旧路径 /admin ==========
    {
      path: '/admin',
      redirect: '/dashboard'
    },

    // ========== 404 ==========
    {
      path: '/:pathMatch(.*)*',
      name: 'not-found',
      component: () => import('@/views/NotFound.vue')
    }
  ]
})

// 路由守卫
router.beforeEach(async (to, _from) => {
  const userStore = useUserStore()

  // 如果有 token 但 userInfo 还没加载，等待加载完成
  if (userStore.token && userStore.isLoading) {
    await new Promise<void>(resolve => {
      const unwatch = watch(
        () => userStore.isLoading,
        (loading) => {
          if (!loading) {
            unwatch()
            resolve()
          }
        },
        { immediate: true }
      )
    })
  }

  // 需要登录的页面
  if (to.meta.requiresAuth && !userStore.isLoggedIn) {
    return '/login'
  }

  // 已登录访问登录页，跳转首页
  if (to.path === '/login' && userStore.isLoggedIn) {
    return '/'
  }

  // 需要 admin 权限的页面
  if (to.meta.requiresAdmin && !userStore.canAccessAdmin) {
    // 非 admin 用户重定向到首页
    return '/'
  }

  // 继续导航
  return true
})

export default router
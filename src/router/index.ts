import { createRouter, createWebHistory } from 'vue-router'
import PostRoleView from '../views/PostRoleView.vue'
import BrowseRolesView from '../views/BrowseRolesView.vue'
import RoleDetailView from '../views/RoleDetailView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: PostRoleView },
    { path: '/roles', component: BrowseRolesView },
    { path: '/role/:id', component: RoleDetailView },
  ],
})

export default router

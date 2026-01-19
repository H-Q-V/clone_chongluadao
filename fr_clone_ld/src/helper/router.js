import { createRouter, createWebHistory } from "vue-router";
import HomeLayout from "../Layout/HomeLayout.vue";
const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: "/",
      // name: 'Home',
      component: HomeLayout,
      children: [
        {
          path: "",
          name: "Home",
          component: () => import("../views/Home/Dashboard.vue"),
        },
        {
          path: "/CheckWebsite",
          name: "CheckWebsite",
          component: () => import("../views/CheckWebsite/index.vue"),
        },
        {
          path: "/CheckWebsite/WebFising",
          name: "WebFising",
          component: () => import("../views/CheckWebsite/WebFising.vue"),
        },
        // {
        //     path: 'dashboard',
        //     name: 'dashboard',
        //     component: () => import('../views/Home/Dashboard.vue'),
        // }
      ],
    },
  ],
});
export default router;

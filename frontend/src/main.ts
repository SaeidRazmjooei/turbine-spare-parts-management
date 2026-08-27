/**
 * Turbine Spare Parts & Inventory Management System
 * Vue 3 Application Entry Point
 */
import { createPinia } from "pinia";
import { createApp } from "vue";

import App from "./App.vue";
import router from "./router";
import "./assets/main.css";

const app = createApp(App);

// State management
app.use(createPinia());

// Routing
app.use(router);

// Mount
app.mount("#app");

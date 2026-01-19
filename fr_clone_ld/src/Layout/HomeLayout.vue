<script setup>
import Header from '../components/header.vue'
import Footer from '../components/footer.vue'
</script>
<template>
    <div>
        <Header />
        <main>
           <router-view />
        </main>
        <Footer />
    </div>
</template>
<style scoped></style>

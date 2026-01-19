<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'  // Thêm import
import InputGroup from "primevue/inputgroup"
import InputText from "primevue/inputtext"
import Button from "primevue/button"

const router = useRouter()  // Thêm router
const url = ref('')
const result = ref(null)
const loading = ref(false)

const analyzeUrl = async () => {
  if (!url.value) return
  
  // Chuyển hướng sang trang CheckWebsite với URL query
  router.push({ 
    name: 'CheckWebsite',
    query: { url: url.value } 
  })
}
</script>
<template>
  <div
    class="relative min-h-screen bg-cover bg-center"
    style="
      background-image: url('https://chongluadao.vn/static/images/HomepageBG.webp');
    "
  >
    <div>
      <div class="flex flex-col items-center min-h-screen justify-center">
        <span class="text-2l font-bold text-white mb-8"
          >BẠN CÓ ĐANG LƯỚT MẠNG AN TOÀN KHÔNG ?</span
        >
        <div class="max-w-md mx-auto">
          <InputGroup>
            <InputText 
            v-model="url"
            placeholder="Nhập URL để kiểm tra..." 
            class="p-2 flex-1"
          />
            <Button
              icon="pi pi-search"
              severity="warning"
              class="bg-blue-500 hover:bg-blue-600 text-white font-bold py-2 px-4 rounded"
              :loading="loading"
              @click="analyzeUrl"
            />
          </InputGroup>
        </div>
        <!-- Hiển thị kết quả hoặc lỗi -->
        <!-- <div v-if="result" class="mt-8 p-4 bg-white rounded shadow max-w-md text-black">
          <h3 v-if="!result.error" class="font-bold text-green-600">Kết quả phân tích:</h3>
          <h3 v-else class="font-bold text-red-600">Lỗi:</h3>
          
          <div v-if="result.error">
            <p>{{ result.error }}</p>
          </div>
          <div v-else>
            <p>URL: {{ result.url }}</p>
            <p>Điểm an toàn: {{ result.totalScore }}/10</p>
            <p>Trạng thái: {{ result.safety }}</p>
            <p>Tech Score: {{ result.techScore }}</p>
            <p>WHOIS Score: {{ result.whoisScore }}</p>
            <p>Content Score: {{ result.contentScore }}</p>
          </div>
        </div> -->

      </div>
      <div></div>
    </div>
  </div>
</template>

<style scoped></style>

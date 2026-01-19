<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import InputGroup from "primevue/inputgroup"
import InputText from "primevue/inputtext"
import Button from "primevue/button"

const router = useRouter()
const route = useRoute()
const url = ref('')

// Nhận URL từ query khi component mount
onMounted(() => {
  if (route.query.url) {
    url.value = route.query.url
    console.log('Received URL:', url.value)
  }
})

const goToDashboard = () => {
  if (!url.value) return
  router.push({ name: 'Dashboard', query: { url: url.value } })
}

// Thêm function để chuyển sang trang WebFising
const goToWebFising = () => {
  if (!url.value) return
  router.push({ name: 'WebFising', query: { url: url.value } })
}

// Function để chuyển đến danh sách không an toàn
const goToUnsafeList = () => {
  window.open('https://tinnhiemmang.vn/website-lua-dao', '_blank')
}

// Function để chuyển đến danh sách an toàn (có thể thêm URL khác)
const goToSafeList = () => {
  // Có thể thêm URL cho danh sách an toàn
  window.open('https://tinnhiemmang.vn/', '_blank')
}
</script>

<template>
  <div class="">
    <div
      class="flex flex-col items-center justify-center bg-primary-button_color_header min-h-60 rounded-b-3xl pt-16"
    >
      <div class="">
        <span class="text-white font-bold text-4xl">Kiểm tra trang web</span>
      </div>

      <div class="mt-8 max-w-md mx-auto">
        <InputGroup>
          <InputText 
            v-model="url" 
            placeholder="Nhập URL để kiểm tra..." 
            class="p-2" 
          />
          <Button
            icon="pi pi-search"
            severity="warning"
            class="bg-green-500 hover:bg-blue-600 text-white font-bold py-2 px-4 rounded"
            @click="goToDashboard"  
          />
        </InputGroup>
      </div>
    </div>

    <!-- body -->
    <div class="p-8 bg-gray-50 min-h-screen">
      <div class="max-w-8xl mx-auto">
        <h2 class="text-3xl font-bold text-center mb-8 text-gray-800">
          Kết quả phân tích
        </h2>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
          <!-- Div 1: Đánh giá kỹ thuật -->
          <div
            class="bg-white p-6 rounded-lg shadow-md border-l-4 border-blue-500"
          >
            <h3 class="text-xl font-bold text-gray-800 mb-4">
              Đánh giá Kỹ thuật
            </h3>
            <p class="text-gray-600 mb-4">Phân tích thêm bằng AI</p>
            <button 
              class="bg-blue-500 text-white font-bold py-2 px-4 rounded"
              @click="goToWebFising"
            >
              Xem chi tiết
            </button>
          </div>

          <!-- Div 2: Thông tin domain -->
          <div
            class="bg-white p-6 rounded-lg shadow-md border-l-4 border-green-500"
          >
            <h3 class="text-xl font-bold text-gray-800 mb-4">
              Kết quả từ bên thứ 3
            </h3>
          </div>

          <!-- Div 3: Phân tích nội dung -->
          <div
            class="bg-white p-6 rounded-lg shadow-md border-l-4 border-purple-500"
          >
            <h3 class="text-xl font-bold text-gray-800 mb-4">
              Ảnh chụp màn hình
            </h3>
          </div>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mt-6">

        <!-- 1️⃣ Thông tin căn bản -->
        <div class="bg-white p-6 rounded-lg shadow-md border-l-4 border-blue-500">
          <h3 class="text-xl font-bold text-gray-800 mb-4">Thông tin căn bản</h3>
          <p class="text-gray-600 mb-2"><strong>IP:</strong> 157.240.199.35</p>
          <p class="text-gray-600 mb-2"><strong>IP có vị trí:</strong> Shek O</p>
          <p class="text-gray-600"><strong>Nhà cung cấp:</strong> AS32934 Facebook, Inc.</p>
        </div>

        <!-- 2️⃣ Kiểm tra thêm -->
        <div class="bg-white p-6 rounded-lg shadow-md border-l-4 border-green-500">
          <h3 class="text-xl font-bold text-gray-800 mb-4">Kiểm tra thêm</h3>

          <div class="space-y-3">
            <a href="https://www.virustotal.com/" class="block bg-blue-600 hover:bg-blue-700 text-white text-center font-semibold py-2 px-4 rounded transition">Virustotal</a>
            <a href="https://urlscan.io/" class="block bg-red-500 hover:bg-red-600 text-white text-center font-semibold py-2 px-4 rounded transition">URLScan</a>
            <a href="#" class="block bg-red-600 hover:bg-red-700 text-white text-center font-semibold py-2 px-4 rounded transition">Scamadviser</a>
            <a href="#" class="block bg-green-500 hover:bg-green-600 text-white text-center font-semibold py-2 px-4 rounded transition">Nhóm Discord ChongLuaDao</a>
            <a href="#" class="block bg-green-500 hover:bg-green-600 text-white text-center font-semibold py-2 px-4 rounded transition">Nhóm Telegram ChongLuaDao</a>
          </div>
        </div>

        <!-- 3️⃣ Cơ sở dữ liệu -->
        <div class="bg-white p-6 rounded-lg shadow-md border-l-4 border-purple-500">
          <h3 class="text-xl font-bold text-gray-800 mb-4">Cơ sở dữ liệu</h3>
          <div class="space-y-3">
            <button 
              class="w-full bg-black text-white font-semibold py-2 px-4 rounded flex items-center justify-between hover:bg-gray-800 transition"
              @click="goToUnsafeList"
            >
              <span>Danh sách không an toàn</span>
              <span>→</span>
            </button>
            <button 
              class="w-full border border-black text-black font-semibold py-2 px-4 rounded flex items-center justify-between hover:bg-gray-100 transition"
              @click="goToSafeList"
            >
              <span>Danh sách an toàn</span>
              <span>→</span>
            </button>
          </div>
        </div>

        <!-- 4️⃣ Báo cáo -->
        <div class="bg-white p-6 rounded-lg shadow-md border-l-4 border-red-500">
          <h3 class="text-xl font-bold text-gray-800 mb-4">Báo cáo</h3>
          <p class="text-gray-600 mb-4">Báo cáo trang web này nếu bạn thấy có dấu hiệu nghi ngờ!</p>
          <button class="w-full bg-green-500 hover:bg-green-600 text-white font-bold py-2 px-4 rounded">
            Báo cáo ngay
          </button>
        </div>

      </div>
      </div>
    </div>
  </div>
</template>
<style scoped></style>

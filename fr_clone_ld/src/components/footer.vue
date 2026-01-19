<template>
  <footer class="bg-[#1E555F] text-white py-10 px-6 md:px-16 relative">
    <div class="grid grid-cols-1 md:grid-cols-3 items-center gap-6">
      <!-- Logo + Thông tin -->
      <div>
        <h2 class="text-4xl font-bold leading-tight">
          Chống<br />
          <span class="inline-flex items-center">
            Lừ
            <span class="text-green-400">@</span>
            <span>đảo</span>
          </span>
        </h2>
      </div>

      <!-- Giữa -->
      <div class="flex flex-col items-center text-center">
        <p class="font-medium mb-2">Thành viên của Hiệp hội an ninh mạng Quốc gia</p>
        <img
          src="https://tinnhiemmang.vn/Content/EndUser/Images/badge-trust.svg"
          alt="NCA"
          class="h-20"
        />
      </div>

      <!-- Liên kết mạng xã hội -->
      <div class="flex justify-center md:justify-end space-x-3">
        <a href="#" class="text-2xl hover:opacity-80"><i class="fab fa-facebook"></i></a>
        <a href="#" class="text-2xl hover:opacity-80"><i class="fab fa-envelope"></i></a>
        <a href="#" class="text-2xl hover:opacity-80"><i class="fab fa-users"></i></a>
        <a href="#" class="text-2xl hover:opacity-80"><i class="fab fa-telegram"></i></a>
        <a href="#" class="text-2xl hover:opacity-80"><i class="fab fa-tiktok"></i></a>
      </div>
    </div>

    <div class="mt-10 border-t border-white/20 pt-4 text-sm">
      <p>
        Bản quyền © <strong>ChongLuaDao 2025</strong><br />
        Liên hệ: <a href="mailto:info@chongluadao.vn" class="text-green-400 underline">info@chongluadao.vn</a><br />
        Công ty TNHH Doanh Nghiệp Xã Hội Chống Lừa Đảo - Mã số thuế <strong>0317043919</strong>
      </p>
      <div class="mt-4 flex flex-col md:flex-row justify-between text-xs text-gray-300">
        <p>
          Thiết kế bởi:
          <span class="text-yellow-400">Collective Design Agency</span>
        </p>
        <p>
          Lập trình bởi:
          <span class="text-yellow-400">HQV</span>
        </p>
      </div>
    </div>

    <!-- Nút cuộn lên -->
    <button
      @click="scrollToTop"
      class="fixed bottom-6 left-6 bg-green-500 hover:bg-green-600 text-white rounded-full w-10 h-10 flex items-center justify-center shadow-lg"
    >
      <i class="fas fa-arrow-up"></i>
    </button>

    <!-- Nút chat -->
    <button
      class="fixed bottom-6 right-6 bg-green-500 hover:bg-green-600 text-white rounded-full w-12 h-12 flex items-center justify-center shadow-lg"
    >
      <i class="fas fa-comment"></i>
    </button>
  </footer>
</template>

<script setup>
const scrollToTop = () => {
  window.scrollTo({ top: 0, behavior: 'smooth' })
}
</script>

<style scoped>
@import "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css";
</style>

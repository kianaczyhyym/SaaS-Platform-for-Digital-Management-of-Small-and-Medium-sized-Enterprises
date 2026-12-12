<template>
  <div style="padding: 20px">
    <h2>库存管理</h2>

    <!-- 操作栏 -->
    <el-row :gutter="20" style="margin-bottom: 20px">
      <el-col :span="4">
        <el-button type="primary" @click="showAddGoodsDialog = true">新增商品</el-button>
      </el-col>

      <!-- <el-col :span="6">
        <el-input v-model="searchBarCode" placeholder="扫码或输入条形码" @keyup.enter="handleScan">
          <template #append>
            <el-button @click="handleScan">出入库</el-button>
          </template>
        </el-input>
      </el-col> -->
      <el-col :span="8">
        <el-input v-model="searchBarCode" placeholder="扫码或输入条形码">
          <template #append>
            <el-button @click="handleStock(1)" style="margin-right: 8px">入库</el-button>
            <el-button type="warning" @click="handleStock(2)">出库</el-button>
          </template>
        </el-input>
      </el-col>
    </el-row>

    <!-- 商品列表表格 -->
    <el-table :data="goodsList" border stripe>
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="name" label="商品名称" />
      <el-table-column prop="specification" label="规格" />
      <el-table-column prop="unit" label="单位" width="80" />
      <el-table-column prop="bar_code" label="条形码" />
      <el-table-column prop="price" label="单价" width="100" />
      <el-table-column label="当前库存" width="120">
        <template #default="scope">
          <span
            :style="{
              color: scope.row.current_quantity <= scope.row.alert_threshold ? 'red' : 'black',
            }"
          >
            {{ scope.row.current_quantity || 0 }}
          </span>
        </template>
      </el-table-column>
      <el-table-column label="预警阈值" width="100">
        <template #default="scope">
          {{ scope.row.alert_threshold || 10 }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="200">
        <template #default="scope">
          <el-button size="small" @click="openStockDialog(scope.row, 1)">入库</el-button>
          <el-button size="small" type="warning" @click="openStockDialog(scope.row, 2)"
            >出库</el-button
          >
          <el-button size="small" type="danger" @click="deleteGoods(scope.row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 新增商品对话框 -->
    <el-dialog v-model="showAddGoodsDialog" title="新增商品" width="500px">
      <el-form :model="newGoods" label-width="80px">
        <el-form-item label="商品名称">
          <el-input v-model="newGoods.name" />
        </el-form-item>
        <el-form-item label="规格">
          <el-input v-model="newGoods.specification" />
        </el-form-item>
        <el-form-item label="单位">
          <el-input v-model="newGoods.unit" placeholder="件/个/箱" />
        </el-form-item>
        <el-form-item label="条形码">
          <el-input v-model="newGoods.bar_code" />
        </el-form-item>
        <el-form-item label="单价">
          <el-input-number v-model="newGoods.price" :min="0" :precision="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddGoodsDialog = false">取消</el-button>
        <el-button type="primary" @click="addGoods">确定</el-button>
      </template>
    </el-dialog>

    <!-- 出入库对话框 -->
    <el-dialog v-model="showStockDialog" :title="stockDialogTitle" width="400px">
      <el-form label-width="80px">
        <el-form-item label="商品">
          <span>{{ currentGoods?.name }}</span>
        </el-form-item>
        <el-form-item label="数量">
          <el-input-number v-model="stockQuantity" :min="1" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="stockRemark" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showStockDialog = false">取消</el-button>
        <el-button type="primary" @click="submitStock">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
export default {
  data() {
    return {
      goodsList: [],
      searchBarCode: '',
      showAddGoodsDialog: false,
      newGoods: {
        name: '',
        specification: '',
        unit: '件',
        bar_code: '',
        price: 0,
      },
      showStockDialog: false,
      currentGoods: null,
      stockType: 1, // 1入库 2出库
      stockQuantity: 1,
      stockRemark: '',
    }
  },
  computed: {
    stockDialogTitle() {
      return this.stockType === 1 ? '商品入库' : '商品出库'
    },
  },
  mounted() {
    this.fetchGoods()
  },
  methods: {
    async fetchGoods() {
      const res = await this.$axios.get('/api/goods/', {
        headers: { Authorization: `Bearer ${localStorage.getItem('token')}` },
      })
      this.goodsList = res.data
    },
    async addGoods() {
      await this.$axios.post('/api/goods/', this.newGoods, {
        headers: { Authorization: `Bearer ${localStorage.getItem('token')}` },
      })
      this.showAddGoodsDialog = false
      this.newGoods = { name: '', specification: '', unit: '件', bar_code: '', price: 0 }
      this.fetchGoods()
    },
    async deleteGoods(id) {
      if (confirm('确定删除此商品吗？')) {
        await this.$axios.delete(`/api/goods/${id}/`, {
          headers: { Authorization: `Bearer ${localStorage.getItem('token')}` },
        })
        this.fetchGoods()
      }
    },
    openStockDialog(goods, type) {
      this.currentGoods = goods
      this.stockType = type
      this.stockQuantity = 1
      this.stockRemark = ''
      this.showStockDialog = true
    },
    async submitStock() {
      await this.$axios.post(
        '/api/goods/stock_inout/',
        {
          bar_code: this.currentGoods.bar_code,
          type: this.stockType,
          quantity: this.stockQuantity,
          remark: this.stockRemark,
        },
        {
          headers: { Authorization: `Bearer ${localStorage.getItem('token')}` },
        },
      )
      this.showStockDialog = false
      this.fetchGoods()
    },
    async handleScan() {
      if (!this.searchBarCode) return
      // 查找商品
      const goods = this.goodsList.find((g) => g.bar_code === this.searchBarCode)
      if (!goods) {
        alert('商品不存在')
        return
      }
      // 默认入库，也可改为弹出对话框让用户选择
      this.openStockDialog(goods, 1)
      this.searchBarCode = ''
    },
    handleStock(type) {
      if (!this.searchBarCode) {
        this.$message.warning('请先输入条形码')
        return
      }
      const goods = this.goodsList.find((g) => g.bar_code === this.searchBarCode)
      if (!goods) {
        this.$message.error('商品不存在')
        return
      }
      this.currentGoods = goods
      this.stockType = type
      this.stockQuantity = 1
      this.stockRemark = ''
      this.showStockDialog = true
    },
  },
}
</script>

<template>
  <div style="padding: 20px">
    <h2>客户管理</h2>

    <!-- 操作栏 -->
    <el-row :gutter="20" style="margin-bottom: 20px">
      <el-col :span="4">
        <el-button type="primary" @click="openAddDialog">新增客户</el-button>
      </el-col>
      <el-col :span="4">
        <el-upload
          action="#"
          :auto-upload="false"
          :on-change="handleFileChange"
          :limit="1"
          accept=".xlsx,.xls"
        >
          <el-button>导入Excel</el-button>
        </el-upload>
      </el-col>
      <el-col :span="4">
        <el-button @click="exportExcel">导出Excel</el-button>
      </el-col>
      <el-col :span="12">
        <el-input
          v-model="searchKeyword"
          placeholder="搜索客户名称/联系人/电话"
          clearable
          @clear="fetchCustomers"
          @keyup.enter="fetchCustomers"
        >
          <template #append>
            <el-button @click="fetchCustomers">搜索</el-button>
          </template>
        </el-input>
      </el-col>
    </el-row>

    <!-- 客户表格 -->
    <el-table :data="customers" border stripe v-loading="loading">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="name" label="客户名称" />
      <el-table-column prop="contact_person" label="联系人" />
      <el-table-column prop="phone" label="电话" />
      <el-table-column prop="email" label="邮箱" />
      <el-table-column prop="address" label="地址" show-overflow-tooltip />
      <el-table-column label="操作" width="260" fixed="right">
        <template #default="scope">
          <el-button size="small" @click="openEditDialog(scope.row)">编辑</el-button>
          <el-button size="small" type="info" @click="openRequiredDialog(scope.row)"
            >所需商品</el-button
          >
          <el-button size="small" type="danger" @click="deleteCustomer(scope.row.id)"
            >删除</el-button
          >
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <el-pagination
      class="pagination"
      background
      layout="total, sizes, prev, pager, next, jumper"
      :total="total"
      v-model:current-page="currentPage"
      v-model:page-size="pageSize"
      @current-change="fetchCustomers"
      @size-change="fetchCustomers"
    />

    <!-- 新增/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px">
      <el-form :model="formData" :rules="formRules" ref="formRef" label-width="100px">
        <el-form-item label="客户名称" prop="name">
          <el-input v-model="formData.name" />
        </el-form-item>
        <el-form-item label="联系人" prop="contact_person">
          <el-input v-model="formData.contact_person" />
        </el-form-item>
        <el-form-item label="电话" prop="phone">
          <el-input v-model="formData.phone" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="formData.email" />
        </el-form-item>
        <el-form-item label="地址" prop="address">
          <el-input v-model="formData.address" type="textarea" rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitForm">确定</el-button>
      </template>
    </el-dialog>

    <!-- 所需商品管理对话框 -->
    <el-dialog
      v-model="showRequiredDialog"
      :title="`${currentCustomer.name} - 所需商品`"
      width="800px"
    >
      <el-table :data="requiredGoodsList" border stripe>
        <el-table-column prop="goods_name" label="商品名称" />
        <el-table-column prop="specification" label="规格" />
        <el-table-column prop="unit" label="单位" width="80" />
        <el-table-column label="所需数量" width="150">
          <template #default="scope">
            <el-input-number
              v-model="scope.row.quantity"
              :min="1"
              size="small"
              @change="updateQuantity(scope.row)"
            />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100">
          <template #default="scope">
            <el-button size="small" type="danger" @click="removeRequiredGoods(scope.row)"
              >删除</el-button
            >
          </template>
        </el-table-column>
      </el-table>

      <!-- 添加新商品 -->
      <div style="margin: 20px 0">
        <el-row :gutter="10">
          <el-col :span="12">
            <el-select
              v-model="newGoodsId"
              placeholder="选择商品"
              filterable
              clearable
              style="width: 100%"
            >
              <el-option
                v-for="goods in allGoodsList"
                :key="goods.id"
                :label="`${goods.name} (${goods.specification})`"
                :value="goods.id"
              />
            </el-select>
          </el-col>
          <el-col :span="6">
            <el-input-number v-model="newGoodsQuantity" :min="1" placeholder="数量" />
          </el-col>
          <el-col :span="6">
            <el-button type="primary" @click="addRequiredGoods">添加商品</el-button>
          </el-col>
        </el-row>
      </div>

      <!-- 一键出库按钮 -->
      <div slot="footer" class="dialog-footer">
        <el-button type="warning" @click="batchOutstock">一键出库</el-button>
        <el-button @click="showRequiredDialog = false">关闭</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import * as XLSX from 'xlsx'

export default {
  name: 'Customers',
  data() {
    return {
      customers: [],
      total: 0,
      currentPage: 1,
      pageSize: 10,
      searchKeyword: '',
      loading: false,
      dialogVisible: false,
      dialogTitle: '',
      formData: {
        id: null,
        name: '',
        contact_person: '',
        phone: '',
        email: '',
        address: '',
      },
      formRules: {
        name: [{ required: true, message: '请输入客户名称', trigger: 'blur' }],
        phone: [{ pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号', trigger: 'blur' }],
      },
      importFile: null,

      showRequiredDialog: false,
      currentCustomer: {},
      requiredGoodsList: [],
      allGoodsList: [],
      newGoodsId: null,
      newGoodsQuantity: 1,
    }
  },
  mounted() {
    this.fetchCustomers()
  },
  methods: {
    getAuthHeader() {
      return { Authorization: `Bearer ${localStorage.getItem('token')}` }
    },
    async fetchCustomers() {
      this.loading = true
      try {
        const res = await this.$axios.get('/api/customers/', {
          headers: this.getAuthHeader(),
          params: {
            page: this.currentPage,
            page_size: this.pageSize,
            search: this.searchKeyword,
          },
        })
        // 后端未实现分页和搜索时，res.data 是数组，需要手动处理
        if (Array.isArray(res.data)) {
          this.customers = res.data
          this.total = res.data.length
        } else {
          this.customers = res.data.results || res.data
          this.total = res.data.count || this.customers.length
        }
      } catch (err) {
        console.error(err)
        this.$message.error('获取客户列表失败')
      } finally {
        this.loading = false
      }
    },
    openAddDialog() {
      this.dialogTitle = '新增客户'
      this.formData = { id: null, name: '', contact_person: '', phone: '', email: '', address: '' }
      this.dialogVisible = true
    },
    openEditDialog(row) {
      this.dialogTitle = '编辑客户'
      this.formData = { ...row }
      this.dialogVisible = true
    },
    async submitForm() {
      const isEdit = !!this.formData.id
      const url = `/api/customers/${isEdit ? `${this.formData.id}/` : ''}`
      const method = isEdit ? 'put' : 'post'
      try {
        await this.$axios[method](url, this.formData, { headers: this.getAuthHeader() })
        this.$message.success(isEdit ? '修改成功' : '新增成功')
        this.dialogVisible = false
        this.fetchCustomers()
      } catch (err) {
        this.$message.error('操作失败')
      }
    },
    async deleteCustomer(id) {
      await this.$confirm('确定删除该客户吗？', '提示', { type: 'warning' })
      try {
        await this.$axios.delete(`/api/customers/${id}/`, {
          headers: this.getAuthHeader(),
        })
        this.$message.success('删除成功')
        this.fetchCustomers()
      } catch (err) {
        this.$message.error('删除失败')
      }
    },
    handleFileChange(file) {
      this.importFile = file.raw
    },
    async exportExcel() {
      const data = this.customers.map((c) => ({
        ID: c.id,
        客户名称: c.name,
        联系人: c.contact_person,
        电话: c.phone,
        邮箱: c.email,
        地址: c.address,
      }))
      const ws = XLSX.utils.json_to_sheet(data)
      const wb = XLSX.utils.book_new()
      XLSX.utils.book_append_sheet(wb, ws, '客户列表')
      XLSX.writeFile(wb, `客户数据_${new Date().toISOString().slice(0, 19)}.xlsx`)
    },
    async importExcel() {
      if (!this.importFile) return
      const reader = new FileReader()
      reader.onload = async (e) => {
        const data = new Uint8Array(e.target.result)
        const workbook = XLSX.read(data, { type: 'array' })
        const sheet = workbook.Sheets[workbook.SheetNames[0]]
        const rows = XLSX.utils.sheet_to_json(sheet)
        // 逐行提交到后端
        for (const row of rows) {
          await this.$axios
            .post(
              '/api/customers/',
              {
                name: row['客户名称'] || row['name'],
                contact_person: row['联系人'] || row['contact_person'],
                phone: row['电话'] || row['phone'],
                email: row['邮箱'] || row['email'],
                address: row['地址'] || row['address'],
              },
              { headers: this.getAuthHeader() },
            )
            .catch((e) => console.error(e))
        }
        this.$message.success('导入完成')
        this.importFile = null
        this.fetchCustomers()
      }
      reader.readAsArrayBuffer(this.importFile)
    },

    async openRequiredDialog(row) {
      this.currentCustomer = row
      this.showRequiredDialog = true
      await this.fetchRequiredGoods()
      await this.fetchAllGoods()
    },
    async fetchRequiredGoods() {
      const res = await this.$axios.get(
        `/api/customers/${this.currentCustomer.id}/required_goods/`,
        {
          headers: this.getAuthHeader(),
        },
      )
      this.requiredGoodsList = res.data
    },
    async fetchAllGoods() {
      const res = await this.$axios.get('/api/goods/', {
        headers: this.getAuthHeader(),
      })
      this.allGoodsList = res.data
    },
    async addRequiredGoods() {
      if (!this.newGoodsId) {
        this.$message.warning('请选择商品')
        return
      }
      try {
        await this.$axios.post(
          `/api/customers/${this.currentCustomer.id}/add_required_goods/`,
          {
            goods_id: this.newGoodsId,
            quantity: this.newGoodsQuantity,
          },
          { headers: this.getAuthHeader() },
        )
        this.$message.success('添加成功')
        this.newGoodsId = null
        this.newGoodsQuantity = 1
        this.fetchRequiredGoods()
      } catch (err) {
        this.$message.error(err.response?.data?.error || '添加失败，可能商品已存在')
      }
    },
    async updateQuantity(item) {
      await this.$axios.put(
        `/api/customers/${this.currentCustomer.id}/update_required_goods/`,
        {
          id: item.id,
          quantity: item.quantity,
        },
        { headers: this.getAuthHeader() },
      )
      this.$message.success('数量已更新')
    },
    async removeRequiredGoods(item) {
      await this.$confirm('确定移除该商品吗？', '提示', { type: 'warning' })
      await this.$axios.delete(
        `/api/customers/${this.currentCustomer.id}/remove_required_goods/?id=${item.id}`,
        {
          headers: this.getAuthHeader(),
        },
      )
      this.$message.success('移除成功')
      this.fetchRequiredGoods()
    },

    async batchOutstock() {
      if (this.requiredGoodsList.length === 0) {
        this.$message.warning('无可出库商品')
        return
      }
      try {
        const res = await this.$axios.post(
          `/api/customers/${this.currentCustomer.id}/batch_outstock/`,
          {},
          {
            headers: this.getAuthHeader(),
          },
        )
        const data = res.data

        // 显示失败警告
        if (data.fail && data.fail.length > 0) {
          let msg = '以下商品出库失败：\n'
          data.fail.forEach((f) => {
            msg += `${f.goods} - 原因：${f.reason} (需要${f.required_qty}，可用${f.available})\n`
          })
          this.$alert(msg, '库存不足', { type: 'warning', dangerouslyUseHTMLString: false })
        }

        // 成功出库的商品
        if (data.success && data.success.length > 0) {
          const successCount = data.success.length
          this.$message.success(`成功出库 ${successCount} 种商品，总金额 ${data.total_amount} 元`)

          // 生成待结算货款
          if (data.unsettled_id) {
            this.$confirm(
              `已生成待结算货款记录，金额 ${data.total_amount} 元，是否前往结算？`,
              '提示',
              {
                confirmButtonText: '去结算',
                cancelButtonText: '稍后',
                type: 'info',
              },
            )
              .then(() => {
                this.$router.push('/unsettled')
              })
              .catch(() => {})
          }
          // 刷新所需商品列表（成功商品已删除）
          this.fetchRequiredGoods()
        } else if (data.success.length === 0 && data.fail.length > 0) {
          this.$message.error('全部出库失败，请检查库存')
        }
      } catch (err) {
        this.$message.error('一键出库失败')
      }
    },
  },
}
</script>

<style scoped>
.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>

<template>
  <div style="padding: 20px">
    <h2>待结算货款</h2>
    <el-table :data="list" border stripe>
      <el-table-column prop="customer_name" label="客户" />
      <el-table-column prop="total_amount" label="金额" />
      <el-table-column prop="outstock_time" label="出库时间" width="180" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="scope">
          <el-tag :type="scope.row.status === 0 ? 'warning' : 'success'">
            {{ scope.row.status === 0 ? '待结算' : '已结算' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="remark" label="备注" />
      <el-table-column label="操作" width="120">
        <template #default="scope">
          <el-button
            v-if="scope.row.status === 0"
            size="small"
            type="primary"
            @click="settle(scope.row)"
            >确认收款</el-button
          >
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script>
export default {
  data() {
    return { list: [] }
  },
  mounted() {
    this.fetchList()
  },
  methods: {
    getAuthHeader() {
      return { Authorization: `Bearer ${localStorage.getItem('token')}` }
    },
    async fetchList() {
      const res = await this.$axios.get('/api/unsettled/', {
        headers: this.getAuthHeader(),
      })
      this.list = res.data
    },
    async settle(row) {
      await this.$confirm(
        `确认收到客户 ${row.customer_name} 的货款 ${row.total_amount} 元？`,
        '提示',
        { type: 'info' },
      )
      await this.$axios.post(
        `/api/unsettled/${row.id}/settle/`,
        {},
        { headers: this.getAuthHeader() },
      )
      this.$message.success('结算成功，已生成收入记录')
      this.fetchList()
    },
  },
}
</script>

<template>
  <div style="padding: 20px">
    <h2>简易财务</h2>

    <!-- 操作栏 -->
    <el-row :gutter="20" style="margin-bottom: 20px">
      <el-col :span="4">
        <el-button type="primary" @click="openAddRecordDialog">新增收支</el-button>
      </el-col>
      <el-col :span="4">
        <el-button @click="openAddInvoiceDialog">上传发票</el-button>
      </el-col>
      <el-col :span="6">
        <el-select v-model="profitPeriod" placeholder="统计周期" @change="fetchProfit">
          <el-option label="按日" value="day" />
          <el-option label="按周" value="week" />
          <el-option label="按月" value="month" />
        </el-select>
      </el-col>
    </el-row>

    <!-- 利润统计图表 -->
    <div style="margin-bottom: 30px">
      <h3>
        利润统计（{{ profitPeriod === 'day' ? '日' : profitPeriod === 'week' ? '周' : '月' }}）
      </h3>
      <div id="profitChart" style="height: 400px"></div>
    </div>

    <!-- 收支记录表格 -->
    <h3>收支记录</h3>
    <el-table :data="records" border stripe>
      <el-table-column prop="record_date" label="日期" width="120" />
      <el-table-column label="类型" width="80">
        <template #default="scope">
          <el-tag :type="scope.row.type === 1 ? 'success' : 'danger'">
            {{ scope.row.type === 1 ? '收入' : '支出' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="amount" label="金额" width="120" />
      <el-table-column prop="category" label="分类" />
      <el-table-column prop="remark" label="备注" />
      <el-table-column prop="user_name" label="操作人" width="100" />
      <el-table-column label="操作" width="100">
        <template #default="scope">
          <el-button size="small" type="danger" @click="deleteRecord(scope.row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 新增收支对话框 -->
    <el-dialog v-model="showRecordDialog" title="新增收支" width="500px">
      <el-form :model="newRecord" label-width="80px">
        <el-form-item label="类型">
          <el-radio-group v-model="newRecord.type">
            <el-radio :label="1">收入</el-radio>
            <el-radio :label="2">支出</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="金额">
          <el-input-number v-model="newRecord.amount" :min="0.01" :precision="2" />
        </el-form-item>
        <el-form-item label="分类">
          <el-input v-model="newRecord.category" placeholder="如：销售收入、办公费用" />
        </el-form-item>
        <el-form-item label="记录日期">
          <el-date-picker v-model="newRecord.record_date" type="date" placeholder="选择日期" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="newRecord.remark" type="textarea" />
        </el-form-item>
      </el-form>
      <el-form-item label="关联客户" v-if="newRecord.type === 1">
        <el-select v-model="newRecord.customer_id" placeholder="选择客户" clearable filterable>
          <el-option v-for="c in customerList" :key="c.id" :label="c.name" :value="c.id" />
        </el-select>
      </el-form-item>

      <template #footer>
        <el-button @click="showRecordDialog = false">取消</el-button>
        <el-button type="primary" @click="addRecord">确定</el-button>
      </template>
    </el-dialog>

    <!-- 上传发票对话框 -->
    <el-dialog v-model="showInvoiceDialog" title="上传发票" width="500px">
      <el-form label-width="80px">
        <el-form-item label="发票号码">
          <el-input v-model="newInvoice.invoice_no" />
        </el-form-item>
        <el-form-item label="发票金额">
          <el-input-number v-model="newInvoice.amount" :min="0.01" :precision="2" />
        </el-form-item>
        <el-form-item label="开票日期">
          <el-date-picker v-model="newInvoice.issue_date" type="date" />
        </el-form-item>
        <el-form-item label="文件">
          <el-upload action="#" :auto-upload="false" :on-change="handleFileChange" :limit="1">
            <el-button>选择PDF/图片</el-button>
          </el-upload>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showInvoiceDialog = false">取消</el-button>
        <el-button type="primary" @click="uploadInvoice">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import * as echarts from 'echarts'

export default {
  data() {
    return {
      records: [],
      profitData: [],
      customerList: [],
      profitPeriod: 'month',
      showRecordDialog: false,
      newRecord: {
        type: 1,
        amount: 0,
        category: '',
        record_date: new Date().toISOString().slice(0, 10),
        remark: '',
      },
      showInvoiceDialog: false,
      newInvoice: {
        invoice_no: '',
        amount: 0,
        issue_date: new Date().toISOString().slice(0, 10),
        file: null,
        customer_id: null,
      },
    }
  },
  mounted() {
    this.fetchRecords()
    this.fetchProfit()
    this.checkAutoFill()
    this.fetchCustomersForSelect()
    // const query = this.$route.query
    // if (query.autoFillAmount && query.type === 'income') {
    //   this.newRecord.amount = parseFloat(query.autoFillAmount)
    //   this.newRecord.type = 1
    //   this.newRecord.remark = '客户一键出库收入'
    //   this.showRecordDialog = true
    //   // 清除 URL 参数避免重复
    //   this.$router.replace({ query: {} })
    // }
  },
  methods: {
    async fetchRecords() {
      const res = await this.$axios.get('/api/finances/', {
        headers: { Authorization: `Bearer ${localStorage.getItem('token')}` },
      })
      this.records = res.data
    },
    async fetchProfit() {
      const res = await this.$axios.get('/api/finances/profit/', {
        params: { period: this.profitPeriod },
        headers: { Authorization: `Bearer ${localStorage.getItem('token')}` },
      })
      this.profitData = res.data
      this.renderChart()
    },
    renderChart() {
      const chartDom = document.getElementById('profitChart')
      if (!chartDom) return
      const myChart = echarts.init(chartDom)
      const dates = this.profitData.map((item) => item.date)
      const incomes = this.profitData.map((item) => item.income)
      const expenses = this.profitData.map((item) => item.expense)
      const profits = this.profitData.map((item) => item.profit)
      myChart.setOption({
        tooltip: { trigger: 'axis' },
        legend: { data: ['收入', '支出', '利润'] },
        xAxis: { type: 'category', data: dates },
        yAxis: { type: 'value' },
        series: [
          { name: '收入', type: 'bar', data: incomes, itemStyle: { color: '#67C23A' } },
          { name: '支出', type: 'bar', data: expenses, itemStyle: { color: '#F56C6C' } },
          { name: '利润', type: 'line', data: profits, itemStyle: { color: '#409EFF' } },
        ],
      })
    },
    openAddRecordDialog() {
      this.newRecord = {
        type: 1,
        amount: 0,
        category: '',
        record_date: new Date().toISOString().slice(0, 10),
        remark: '',
      }
      this.showRecordDialog = true
    },
    async addRecord() {
      await this.$axios.post('/api/finances/', this.newRecord, {
        headers: { Authorization: `Bearer ${localStorage.getItem('token')}` },
      })
      this.showRecordDialog = false
      this.fetchRecords()
      this.fetchProfit()
    },
    async deleteRecord(id) {
      if (confirm('确定删除此记录？')) {
        await this.$axios.delete(`/api/finances/${id}/`, {
          headers: { Authorization: `Bearer ${localStorage.getItem('token')}` },
        })
        this.fetchRecords()
        this.fetchProfit()
      }
    },
    openAddInvoiceDialog() {
      this.newInvoice = {
        invoice_no: '',
        amount: 0,
        issue_date: new Date().toISOString().slice(0, 10),
        file: null,
      }
      this.showInvoiceDialog = true
    },
    handleFileChange(file) {
      this.newInvoice.file = file.raw
    },
    async uploadInvoice() {
      const formData = new FormData()
      formData.append('invoice_no', this.newInvoice.invoice_no)
      formData.append('amount', this.newInvoice.amount)
      formData.append('issue_date', this.newInvoice.issue_date)
      if (this.newInvoice.file) {
        formData.append('file', this.newInvoice.file)
      }
      await this.$axios.post('/api/invoices/', formData, {
        headers: {
          Authorization: `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'multipart/form-data',
        },
      })
      this.showInvoiceDialog = false
      alert('发票上传成功')
    },

    checkAutoFill() {
      const query = this.$route.query
      if (query.autoFill === 'true') {
        this.newRecord = {
          type: 1,
          amount: parseFloat(query.amount),
          category: '销售收入',
          record_date: new Date().toISOString().slice(0, 10),
          remark: query.remark || '',
          customer_id: query.customer_id ? parseInt(query.customer_id) : null,
        }
        this.showRecordDialog = true
        // 清除参数，避免刷新重复弹出
        this.$router.replace({ query: {} })
      }
    },
    async fetchCustomersForSelect() {
      const res = await this.$axios.get('/api/customers/', {
        headers: { Authorization: `Bearer ${localStorage.getItem('token')}` },
      })
      this.customerList = res.data
    },
  },
}
</script>

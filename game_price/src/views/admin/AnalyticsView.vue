<template>
  <div class="analytics-view" v-loading="loading">
    <!-- 顶部统计卡片 -->
    <el-row :gutter="20" style="margin-bottom: 20px">
      <el-col :xs="12" :sm="6" :md="6">
        <el-card class="stat-card stat-card-1" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon">
              <el-icon :size="40">
                <User />
              </el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ dashboardData.total_accounts || 0 }}</div>
              <div class="stat-label">总账号数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="6" :md="6">
        <el-card class="stat-card stat-card-2" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon">
              <el-icon :size="40">
                <CircleCheck />
              </el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ dashboardData.approved_accounts || 0 }}</div>
              <div class="stat-label">已审核通过</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="6" :md="6">
        <el-card class="stat-card stat-card-3" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon">
              <Clock />
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ dashboardData.pending_accounts || 0 }}</div>
              <div class="stat-label">待审核</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="6" :md="6">
        <el-card class="stat-card stat-card-4" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon">
              <Avatar />
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ dashboardData.total_users || 0 }}</div>
              <div class="stat-label">总用户数</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 第二行统计卡片 -->
    <el-row :gutter="20" style="margin-bottom: 20px">
      <el-col :xs="12" :sm="6" :md="6">
        <el-card class="stat-card stat-card-5" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon">
              <Money />
            </div>
            <div class="stat-info">
              <div class="stat-value">¥{{ formatPrice(dashboardData.price_stats?.avg_price) }}</div>
              <div class="stat-label">平均价格</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="6" :md="6">
        <el-card class="stat-card stat-card-6" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon">
              <TrendCharts />
            </div>
            <div class="stat-info">
              <div class="stat-value">¥{{ formatPrice(dashboardData.price_stats?.max_price) }}</div>
              <div class="stat-label">最高价格</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="6" :md="6">
        <el-card class="stat-card stat-card-7" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon">
              <ShoppingBag />
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ orderStats.total_orders || 0 }}</div>
              <div class="stat-label">总订单数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="6" :md="6">
        <el-card class="stat-card stat-card-8" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon">
              <Wallet />
            </div>
            <div class="stat-info">
              <div class="stat-value">¥{{ formatPrice(orderStats.total_revenue) }}</div>
              <div class="stat-label">总成交额</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 第一行图表 -->
    <el-row :gutter="20" style="margin-bottom: 20px">
      <el-col :xs="24" :sm="12" :md="12">
        <el-card class="chart-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span class="card-title">
                <el-icon><TrendCharts /></el-icon>
                价格分布
              </span>
            </div>
          </template>
          <div ref="priceChartRef" style="height: 350px"></div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="12">
        <el-card class="chart-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span class="card-title">
                <el-icon><PieChart /></el-icon>
                段位分布
              </span>
            </div>
          </template>
          <div ref="rankChartRef" style="height: 350px"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 第二行图表 -->
    <el-row :gutter="20" style="margin-bottom: 20px">
      <el-col :xs="24" :sm="12" :md="12">
        <el-card class="chart-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span class="card-title">
                <el-icon><Trophy /></el-icon>
                贵族等级分布
              </span>
            </div>
          </template>
          <div ref="vipChartRef" style="height: 350px"></div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="12">
        <el-card class="chart-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span class="card-title">
                <el-icon><DataLine /></el-icon>
                账号发布趋势
              </span>
            </div>
          </template>
          <div ref="timeChartRef" style="height: 350px"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 第三行图表 -->
    <el-row :gutter="20" style="margin-bottom: 20px">
      <el-col :xs="24" :sm="12" :md="12">
        <el-card class="chart-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span class="card-title">
                <el-icon><Connection /></el-icon>
                价格与特征关系
              </span>
            </div>
          </template>
          <div ref="featureChartRef" style="height: 400px"></div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="12">
        <el-card class="chart-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span class="card-title">
                <el-icon><DataAnalysis /></el-icon>
                皮肤数量与价格关系
              </span>
            </div>
          </template>
          <div ref="skinPriceChartRef" style="height: 400px"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 第四行图表 -->
    <el-row :gutter="20" style="margin-bottom: 20px">
      <el-col :xs="24" :sm="12" :md="12">
        <el-card class="chart-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span class="card-title">
                <el-icon><ShoppingCart /></el-icon>
                订单趋势
              </span>
            </div>
          </template>
          <div ref="orderTrendChartRef" style="height: 350px"></div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="12">
        <el-card class="chart-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span class="card-title">
                <el-icon><PieChart /></el-icon>
                订单状态分布
              </span>
            </div>
          </template>
          <div ref="orderStatusChartRef" style="height: 350px"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 第五行图表 -->
    <el-row :gutter="20" style="margin-bottom: 20px">
      <el-col :xs="24" :sm="12" :md="12">
        <el-card class="chart-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span class="card-title">
                <el-icon><UserFilled /></el-icon>
                用户注册趋势
              </span>
            </div>
          </template>
          <div ref="userTrendChartRef" style="height: 350px"></div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="12">
        <el-card class="chart-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span class="card-title">
                <el-icon><PieChart /></el-icon>
                账号状态分布
              </span>
            </div>
          </template>
          <div ref="accountStatusChartRef" style="height: 350px"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 第六行图表 -->
    <el-row :gutter="20" style="margin-bottom: 20px">
      <el-col :xs="24" :sm="12" :md="12">
        <el-card class="chart-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span class="card-title">
                <el-icon><DataAnalysis /></el-icon>
                皮肤数量分布
              </span>
            </div>
          </template>
          <div ref="skinDistChartRef" style="height: 350px"></div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="12">
        <el-card class="chart-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span class="card-title">
                <el-icon><PieChart /></el-icon>
                二次实名分布
              </span>
            </div>
          </template>
          <div ref="secondAuthChartRef" style="height: 350px"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import * as echarts from 'echarts'
import {
  Avatar, CircleCheck, Clock, Connection, DataAnalysis, DataLine, Money, PieChart,
  ShoppingBag, ShoppingCart, Trophy, TrendCharts, User, UserFilled, Wallet
} from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { nextTick, onMounted, onUnmounted, ref } from 'vue'
import { analyticsAPI } from '../../api'

const loading = ref(false)
const dashboardData = ref({})
const orderStats = ref({})
const userStats = ref({})
const accountQuality = ref({})

// 图表引用
const priceChartRef = ref(null)
const rankChartRef = ref(null)
const vipChartRef = ref(null)
const timeChartRef = ref(null)
const featureChartRef = ref(null)
const skinPriceChartRef = ref(null)
const orderTrendChartRef = ref(null)
const orderStatusChartRef = ref(null)
const userTrendChartRef = ref(null)
const accountStatusChartRef = ref(null)
const skinDistChartRef = ref(null)
const secondAuthChartRef = ref(null)

// 图表实例
let charts = {}

// 格式化价格
const formatPrice = (price) => {
  if (!price) return '0.00'
  return price.toFixed(2)
}

// 初始化所有图表
const initCharts = async () => {
  await nextTick()
  
  const chartRefs = {
    price: priceChartRef,
    rank: rankChartRef,
    vip: vipChartRef,
    time: timeChartRef,
    feature: featureChartRef,
    skinPrice: skinPriceChartRef,
    orderTrend: orderTrendChartRef,
    orderStatus: orderStatusChartRef,
    userTrend: userTrendChartRef,
    accountStatus: accountStatusChartRef,
    skinDist: skinDistChartRef,
    secondAuth: secondAuthChartRef
  }
  
  for (const [key, ref] of Object.entries(chartRefs)) {
    if (ref.value) {
      charts[key] = echarts.init(ref.value)
    }
  }
}

// 通用图表主题配置
const getCommonTheme = () => ({
  backgroundColor: 'transparent',
  textStyle: {
    fontFamily: 'Microsoft YaHei, Arial, sans-serif'
  }
})

// 通用tooltip配置
const getCommonTooltip = (formatter) => ({
  trigger: 'axis',
  backgroundColor: 'rgba(20, 20, 20, 0.9)',
  borderColor: '#409eff',
  borderWidth: 1,
  textStyle: { color: '#fff', fontSize: 12 },
  padding: [10, 15],
  formatter: formatter,
  axisPointer: {
    type: 'shadow',
    shadowStyle: {
      color: 'rgba(64, 158, 255, 0.1)'
    }
  }
})

// 通用grid配置
const getCommonGrid = () => ({
  left: '3%',
  right: '4%',
  bottom: '8%',
  top: '10%',
  containLabel: true
})

// 绘制价格分布图表
const renderPriceChart = (data) => {
  if (!charts.price || !data.categories) return
  
  charts.price.setOption({
    ...getCommonTheme(),
    tooltip: getCommonTooltip((params) => {
      const item = params[0]
      return `${item.name}<br/><span style="color: #409eff;">账号数量: ${item.value}个</span>`
    }),
    grid: getCommonGrid(),
    xAxis: {
      type: 'category',
      data: data.categories,
      axisLine: { lineStyle: { color: '#e0e6ed' } },
      axisLabel: { color: '#606266', fontSize: 11 },
      axisTick: { show: false }
    },
    yAxis: {
      type: 'value',
      name: '账号数量',
      nameTextStyle: { color: '#909399', fontSize: 12 },
      axisLine: { lineStyle: { color: '#e0e6ed' } },
      axisLabel: { color: '#606266', fontSize: 11 },
      splitLine: { 
        lineStyle: { color: '#f0f2f5', type: 'dashed' },
        show: true
      }
    },
    series: [{
      name: '账号数量',
      data: data.values,
      type: 'bar',
      barWidth: '65%',
      itemStyle: {
        borderRadius: [6, 6, 0, 0],
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#667eea' },
          { offset: 0.5, color: '#764ba2' },
          { offset: 1, color: '#764ba2' }
        ])
      },
      emphasis: {
        itemStyle: {
          shadowBlur: 15,
          shadowOffsetX: 0,
          shadowColor: 'rgba(102, 126, 234, 0.5)'
        }
      },
      label: {
        show: true,
        position: 'top',
        color: '#606266',
        fontSize: 11,
        fontWeight: 500
      },
      animationDelay: (idx) => idx * 50
    }],
    animationEasing: 'elasticOut'
  })
}

// 绘制段位分布图表
const renderRankChart = (data) => {
  if (!charts.rank || !data.categories) return
  
  const colors = [
    '#667eea', '#764ba2', '#f093fb', '#4facfe', '#00f2fe',
    '#43e97b', '#fa709a', '#fee140', '#30cfd0', '#a8edea',
    '#fed6e3', '#ffecd2'
  ]
  
  charts.rank.setOption({
    ...getCommonTheme(),
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(20, 20, 20, 0.9)',
      borderColor: '#409eff',
      borderWidth: 1,
      textStyle: { color: '#fff', fontSize: 12 },
      formatter: '{b}: {c}个 ({d}%)'
    },
    legend: {
      orient: 'vertical',
      right: 15,
      top: 'center',
      textStyle: { color: '#606266', fontSize: 11 },
      itemGap: 12,
      itemWidth: 12,
      itemHeight: 12
    },
    series: [{
      type: 'pie',
      radius: ['45%', '75%'],
      center: ['35%', '50%'],
      avoidLabelOverlap: true,
      itemStyle: {
        borderRadius: 8,
        borderColor: '#fff',
        borderWidth: 2
      },
      label: {
        show: true,
        formatter: '{b}\n{d}%',
        fontSize: 11,
        color: '#303133',
        fontWeight: 500
      },
      labelLine: {
        show: true,
        length: 15,
        length2: 8,
        lineStyle: { color: '#909399' }
      },
      emphasis: {
        label: {
          show: true,
          fontSize: 13,
          fontWeight: 'bold'
        },
        itemStyle: {
          shadowBlur: 25,
          shadowOffsetX: 0,
          shadowColor: 'rgba(0, 0, 0, 0.3)'
        },
        scale: true,
        scaleSize: 5
      },
      data: data.categories.map((name, index) => ({
        value: data.values[index],
        name,
        itemStyle: {
          color: colors[index % colors.length]
        }
      })),
      animationType: 'scale',
      animationEasing: 'elasticOut',
      animationDelay: (idx) => idx * 80
    }]
  })
}

// 绘制贵族等级分布图表
const renderVipChart = (data) => {
  if (!charts.vip || !data.categories) return
  
  const vipColors = [
    '#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#ffeaa7',
    '#dda15e', '#bc6c25', '#6c5ce7', '#a29bfe', '#fd79a8', '#fdcb6e'
  ]
  
  charts.vip.setOption({
    ...getCommonTheme(),
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(20, 20, 20, 0.9)',
      borderColor: '#409eff',
      borderWidth: 1,
      textStyle: { color: '#fff', fontSize: 12 },
      formatter: '{b}: {c}个 ({d}%)'
    },
    legend: {
      orient: 'horizontal',
      bottom: 10,
      textStyle: { color: '#606266', fontSize: 11 },
      itemGap: 15,
      itemWidth: 12,
      itemHeight: 12
    },
    series: [{
      type: 'pie',
      radius: ['50%', '80%'],
      center: ['50%', '45%'],
      avoidLabelOverlap: true,
      itemStyle: {
        borderRadius: 6,
        borderColor: '#fff',
        borderWidth: 2
      },
      label: {
        show: true,
        formatter: '{b}\n{d}%',
        fontSize: 11,
        color: '#303133',
        fontWeight: 500
      },
      labelLine: {
        show: true,
        length: 20,
        length2: 10,
        lineStyle: { color: '#909399' }
      },
      emphasis: {
        label: {
          show: true,
          fontSize: 13,
          fontWeight: 'bold'
        },
        itemStyle: {
          shadowBlur: 25,
          shadowOffsetX: 0,
          shadowColor: 'rgba(0, 0, 0, 0.3)'
        },
        scale: true,
        scaleSize: 5
      },
      data: data.categories.map((name, index) => ({
        value: data.values[index],
        name,
        itemStyle: {
          color: vipColors[index % vipColors.length]
        }
      })),
      animationType: 'scale',
      animationEasing: 'elasticOut'
    }]
  })
}

// 绘制时间趋势图表
const renderTimeChart = (data) => {
  if (!charts.time || !data.dates) return
  
  charts.time.setOption({
    ...getCommonTheme(),
    tooltip: getCommonTooltip((params) => {
      const item = params[0]
      return `${item.name}<br/><span style="color: #409eff;">发布数量: ${item.value}个</span>`
    }),
    grid: getCommonGrid(),
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: data.dates,
      axisLine: { lineStyle: { color: '#e0e6ed' } },
      axisLabel: { color: '#606266', fontSize: 11, rotate: 45 },
      axisTick: { show: false }
    },
    yAxis: {
      type: 'value',
      name: '发布数量',
      nameTextStyle: { color: '#909399', fontSize: 12 },
      axisLine: { lineStyle: { color: '#e0e6ed' } },
      axisLabel: { color: '#606266', fontSize: 11 },
      splitLine: { 
        lineStyle: { color: '#f0f2f5', type: 'dashed' },
        show: true
      }
    },
    series: [{
      name: '发布数量',
      data: data.counts,
      type: 'line',
      smooth: true,
      symbol: 'circle',
      symbolSize: 8,
      lineStyle: {
        width: 3,
        color: '#667eea'
      },
      itemStyle: {
        color: '#764ba2',
        borderColor: '#fff',
        borderWidth: 2
      },
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(102, 126, 234, 0.6)' },
          { offset: 0.5, color: 'rgba(118, 75, 162, 0.4)' },
          { offset: 1, color: 'rgba(118, 75, 162, 0.1)' }
        ])
      },
      emphasis: {
        focus: 'series',
        itemStyle: {
          shadowBlur: 15,
          shadowOffsetX: 0,
          shadowColor: 'rgba(102, 126, 234, 0.5)'
        }
      },
      animationDelay: (idx) => idx * 30
    }]
  })
}

// 绘制价格与特征关系图表
const renderFeatureChart = (data) => {
  if (!charts.feature || !data.vip_levels) return
  
  charts.feature.setOption({
    ...getCommonTheme(),
    tooltip: getCommonTooltip((params) => {
      const item = params[0]
      return `${item.name}<br/><span style="color: #409eff;">平均价格: ¥${item.value.toFixed(2)}</span>`
    }),
    grid: getCommonGrid(),
    xAxis: {
      type: 'category',
      data: data.vip_levels,
      axisLine: { lineStyle: { color: '#e0e6ed' } },
      axisLabel: { color: '#606266', fontSize: 11 },
      axisTick: { show: false }
    },
    yAxis: {
      type: 'value',
      name: '平均价格 (¥)',
      nameTextStyle: { color: '#909399', fontSize: 12 },
      axisLine: { lineStyle: { color: '#e0e6ed' } },
      axisLabel: {
        color: '#606266',
        fontSize: 11,
        formatter: (value) => `¥${value.toFixed(0)}`
      },
      splitLine: { 
        lineStyle: { color: '#f0f2f5', type: 'dashed' },
        show: true
      }
    },
    series: [{
      name: '平均价格',
      data: data.avg_prices,
      type: 'bar',
      barWidth: '55%',
      itemStyle: {
        borderRadius: [6, 6, 0, 0],
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#f093fb' },
          { offset: 0.5, color: '#4facfe' },
          { offset: 1, color: '#4facfe' }
        ])
      },
      emphasis: {
        itemStyle: {
          shadowBlur: 15,
          shadowOffsetX: 0,
          shadowColor: 'rgba(79, 172, 254, 0.5)'
        }
      },
      label: {
        show: true,
        position: 'top',
        formatter: (params) => `¥${params.value.toFixed(0)}`,
        color: '#606266',
        fontSize: 11,
        fontWeight: 500
      },
      animationDelay: (idx) => idx * 50
    }]
  })
}

// 绘制皮肤数量与价格关系图表
const renderSkinPriceChart = (data) => {
  if (!charts.skinPrice || !data.skin_data || data.skin_data.length === 0) return
  
  const skinData = data.skin_data.map(item => [item.skin_count, item.price])
  
  charts.skinPrice.setOption({
    ...getCommonTheme(),
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(20, 20, 20, 0.9)',
      borderColor: '#409eff',
      borderWidth: 1,
      textStyle: { color: '#fff', fontSize: 12 },
      formatter: (params) => {
        const data = params.value
        return `皮肤数量: <span style="color: #409eff;">${data[0]}个</span><br/>价格: <span style="color: #67c23a;">¥${data[1].toFixed(2)}</span>`
      }
    },
    grid: {
      left: '3%',
      right: '7%',
      bottom: '8%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'value',
      name: '皮肤数量',
      nameLocation: 'middle',
      nameGap: 30,
      nameTextStyle: { color: '#909399', fontSize: 12 },
      axisLine: { lineStyle: { color: '#e0e6ed' } },
      axisLabel: { color: '#606266', fontSize: 11 },
      splitLine: { 
        lineStyle: { color: '#f0f2f5', type: 'dashed' },
        show: true
      }
    },
    yAxis: {
      type: 'value',
      name: '价格 (¥)',
      nameLocation: 'middle',
      nameGap: 50,
      nameTextStyle: { color: '#909399', fontSize: 12 },
      axisLine: { lineStyle: { color: '#e0e6ed' } },
      axisLabel: {
        color: '#606266',
        fontSize: 11,
        formatter: (value) => `¥${value.toFixed(0)}`
      },
      splitLine: { 
        lineStyle: { color: '#f0f2f5', type: 'dashed' },
        show: true
      }
    },
    series: [{
      name: '账号分布',
      type: 'scatter',
      data: skinData,
      symbolSize: (data) => Math.max(10, Math.min(25, data[1] / 50)),
      itemStyle: {
        color: new echarts.graphic.RadialGradient(0.5, 0.5, 0.5, [
          { offset: 0, color: 'rgba(102, 126, 234, 0.8)' },
          { offset: 0.7, color: 'rgba(118, 75, 162, 0.5)' },
          { offset: 1, color: 'rgba(118, 75, 162, 0.2)' }
        ]),
        borderColor: '#fff',
        borderWidth: 1.5
      },
      emphasis: {
        itemStyle: {
          shadowBlur: 15,
          shadowOffsetX: 0,
          shadowColor: 'rgba(102, 126, 234, 0.5)'
        },
        scale: true,
        scaleSize: 3
      },
      animationDelay: (idx) => idx * 5
    }]
  })
}

// 绘制订单趋势图表
const renderOrderTrendChart = (data) => {
  if (!charts.orderTrend || !data.daily_orders) return
  
  charts.orderTrend.setOption({
    ...getCommonTheme(),
    tooltip: getCommonTooltip((params) => {
      const item = params[0]
      return `${item.name}<br/><span style="color: #409eff;">订单数: ${item.value}个</span>`
    }),
    grid: getCommonGrid(),
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: data.daily_orders.dates || [],
      axisLine: { lineStyle: { color: '#e0e6ed' } },
      axisLabel: { color: '#606266', fontSize: 11, rotate: 45 },
      axisTick: { show: false }
    },
    yAxis: {
      type: 'value',
      name: '订单数量',
      nameTextStyle: { color: '#909399', fontSize: 12 },
      axisLine: { lineStyle: { color: '#e0e6ed' } },
      axisLabel: { color: '#606266', fontSize: 11 },
      splitLine: { 
        lineStyle: { color: '#f0f2f5', type: 'dashed' },
        show: true
      }
    },
    series: [{
      name: '订单数量',
      data: data.daily_orders.counts || [],
      type: 'line',
      smooth: true,
      symbol: 'circle',
      symbolSize: 8,
      lineStyle: {
        width: 3,
        color: '#67c23a'
      },
      itemStyle: {
        color: '#85ce61',
        borderColor: '#fff',
        borderWidth: 2
      },
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(103, 194, 58, 0.6)' },
          { offset: 0.5, color: 'rgba(133, 206, 97, 0.4)' },
          { offset: 1, color: 'rgba(133, 206, 97, 0.1)' }
        ])
      },
      emphasis: {
        focus: 'series',
        itemStyle: {
          shadowBlur: 15,
          shadowOffsetX: 0,
          shadowColor: 'rgba(103, 194, 58, 0.5)'
        }
      }
    }]
  })
}

// 绘制订单状态分布图表
const renderOrderStatusChart = (data) => {
  if (!charts.orderStatus || !data.status_counts) return
  
  const statusMap = {
    'pending': '待支付',
    'paid': '已支付',
    'shipped': '已发送',
    'completed': '已完成',
    'cancelled': '已取消',
    'refunded': '已退款'
  }
  
  const statusColors = {
    'pending': '#e6a23c',
    'paid': '#409eff',
    'shipped': '#909399',
    'completed': '#67c23a',
    'cancelled': '#f56c6c',
    'refunded': '#f56c6c'
  }
  
  const chartData = Object.entries(data.status_counts).map(([key, value]) => ({
    name: statusMap[key] || key,
    value,
    itemStyle: { color: statusColors[key] || '#909399' }
  }))
  
  charts.orderStatus.setOption({
    ...getCommonTheme(),
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(20, 20, 20, 0.9)',
      borderColor: '#409eff',
      borderWidth: 1,
      textStyle: { color: '#fff', fontSize: 12 },
      formatter: '{b}: {c}个 ({d}%)'
    },
    legend: {
      orient: 'vertical',
      right: 15,
      top: 'center',
      textStyle: { color: '#606266', fontSize: 11 },
      itemGap: 12
    },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['35%', '50%'],
      avoidLabelOverlap: true,
      itemStyle: {
        borderRadius: 8,
        borderColor: '#fff',
        borderWidth: 2
      },
      label: {
        show: true,
        formatter: '{b}\n{d}%',
        fontSize: 11,
        color: '#303133',
        fontWeight: 500
      },
      labelLine: {
        show: true,
        length: 15,
        length2: 8
      },
      emphasis: {
        label: {
          show: true,
          fontSize: 13,
          fontWeight: 'bold'
        },
        itemStyle: {
          shadowBlur: 25,
          shadowOffsetX: 0,
          shadowColor: 'rgba(0, 0, 0, 0.3)'
        },
        scale: true,
        scaleSize: 5
      },
      data: chartData
    }]
  })
}

// 绘制用户注册趋势图表
const renderUserTrendChart = (data) => {
  if (!charts.userTrend || !data.daily_users) return
  
  charts.userTrend.setOption({
    ...getCommonTheme(),
    tooltip: getCommonTooltip((params) => {
      const item = params[0]
      return `${item.name}<br/><span style="color: #409eff;">注册数: ${item.value}人</span>`
    }),
    grid: getCommonGrid(),
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: data.daily_users.dates || [],
      axisLine: { lineStyle: { color: '#e0e6ed' } },
      axisLabel: { color: '#606266', fontSize: 11, rotate: 45 },
      axisTick: { show: false }
    },
    yAxis: {
      type: 'value',
      name: '注册人数',
      nameTextStyle: { color: '#909399', fontSize: 12 },
      axisLine: { lineStyle: { color: '#e0e6ed' } },
      axisLabel: { color: '#606266', fontSize: 11 },
      splitLine: { 
        lineStyle: { color: '#f0f2f5', type: 'dashed' },
        show: true
      }
    },
    series: [{
      name: '注册人数',
      data: data.daily_users.counts || [],
      type: 'line',
      smooth: true,
      symbol: 'circle',
      symbolSize: 8,
      lineStyle: {
        width: 3,
        color: '#f56c6c'
      },
      itemStyle: {
        color: '#f78989',
        borderColor: '#fff',
        borderWidth: 2
      },
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(245, 108, 108, 0.6)' },
          { offset: 0.5, color: 'rgba(247, 137, 137, 0.4)' },
          { offset: 1, color: 'rgba(247, 137, 137, 0.1)' }
        ])
      },
      emphasis: {
        focus: 'series',
        itemStyle: {
          shadowBlur: 15,
          shadowOffsetX: 0,
          shadowColor: 'rgba(245, 108, 108, 0.5)'
        }
      }
    }]
  })
}

// 绘制账号状态分布图表
const renderAccountStatusChart = (data) => {
  if (!charts.accountStatus || !dashboardData.value) return
  
  // 从dashboard数据中获取账号状态统计
  const statusData = [
    { name: '待审核', value: dashboardData.value.pending_accounts || 0, color: '#e6a23c' },
    { name: '已通过', value: dashboardData.value.approved_accounts || 0, color: '#67c23a' },
    { name: '已拒绝', value: (dashboardData.value.total_accounts || 0) - (dashboardData.value.approved_accounts || 0) - (dashboardData.value.pending_accounts || 0), color: '#f56c6c' }
  ].filter(item => item.value > 0)
  
  charts.accountStatus.setOption({
    ...getCommonTheme(),
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(20, 20, 20, 0.9)',
      borderColor: '#409eff',
      borderWidth: 1,
      textStyle: { color: '#fff', fontSize: 12 },
      formatter: '{b}: {c}个 ({d}%)'
    },
    legend: {
      orient: 'vertical',
      right: 15,
      top: 'center',
      textStyle: { color: '#606266', fontSize: 12 },
      itemGap: 20
    },
    series: [{
      type: 'pie',
      radius: ['45%', '75%'],
      center: ['35%', '50%'],
      avoidLabelOverlap: true,
      itemStyle: {
        borderRadius: 8,
        borderColor: '#fff',
        borderWidth: 2
      },
      label: {
        show: true,
        formatter: '{b}\n{d}%',
        fontSize: 12,
        color: '#303133',
        fontWeight: 500
      },
      labelLine: {
        show: true,
        length: 20,
        length2: 10
      },
      emphasis: {
        label: {
          show: true,
          fontSize: 14,
          fontWeight: 'bold'
        },
        itemStyle: {
          shadowBlur: 25,
          shadowOffsetX: 0,
          shadowColor: 'rgba(0, 0, 0, 0.3)'
        },
        scale: true,
        scaleSize: 5
      },
      data: statusData.map(item => ({
        name: item.name,
        value: item.value,
        itemStyle: {
          color: item.color
        }
      }))
    }]
  })
}

// 绘制皮肤数量分布图表
const renderSkinDistChart = (data) => {
  if (!charts.skinDist || !data.skin_distribution) return
  
  const categories = Object.keys(data.skin_distribution)
  const values = Object.values(data.skin_distribution)
  
  charts.skinDist.setOption({
    ...getCommonTheme(),
    tooltip: getCommonTooltip((params) => {
      const item = params[0]
      return `${item.name}<br/><span style="color: #409eff;">账号数: ${item.value}个</span>`
    }),
    grid: getCommonGrid(),
    xAxis: {
      type: 'category',
      data: categories,
      axisLine: { lineStyle: { color: '#e0e6ed' } },
      axisLabel: { color: '#606266', fontSize: 11 },
      axisTick: { show: false }
    },
    yAxis: {
      type: 'value',
      name: '账号数量',
      nameTextStyle: { color: '#909399', fontSize: 12 },
      axisLine: { lineStyle: { color: '#e0e6ed' } },
      axisLabel: { color: '#606266', fontSize: 11 },
      splitLine: { 
        lineStyle: { color: '#f0f2f5', type: 'dashed' },
        show: true
      }
    },
    series: [{
      name: '账号数量',
      data: values,
      type: 'bar',
      barWidth: '60%',
      itemStyle: {
        borderRadius: [6, 6, 0, 0],
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#fa709a' },
          { offset: 0.5, color: '#fee140' },
          { offset: 1, color: '#fee140' }
        ])
      },
      emphasis: {
        itemStyle: {
          shadowBlur: 15,
          shadowOffsetX: 0,
          shadowColor: 'rgba(250, 112, 154, 0.5)'
        }
      },
      label: {
        show: true,
        position: 'top',
        color: '#606266',
        fontSize: 11,
        fontWeight: 500
      }
    }]
  })
}

// 绘制二次实名分布图表
const renderSecondAuthChart = (data) => {
  if (!charts.secondAuth || !data.second_auth_distribution) return
  
  const categories = Object.keys(data.second_auth_distribution)
  const values = Object.values(data.second_auth_distribution)
  
  const colors = ['#409eff', '#67c23a', '#e6a23c', '#f56c6c']
  
  charts.secondAuth.setOption({
    ...getCommonTheme(),
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(20, 20, 20, 0.9)',
      borderColor: '#409eff',
      borderWidth: 1,
      textStyle: { color: '#fff', fontSize: 12 },
      formatter: '{b}: {c}个 ({d}%)'
    },
    legend: {
      orient: 'horizontal',
      bottom: 10,
      textStyle: { color: '#606266', fontSize: 11 },
      itemGap: 20
    },
    series: [{
      type: 'pie',
      radius: ['50%', '80%'],
      center: ['50%', '45%'],
      avoidLabelOverlap: true,
      itemStyle: {
        borderRadius: 6,
        borderColor: '#fff',
        borderWidth: 2
      },
      label: {
        show: true,
        formatter: '{b}\n{d}%',
        fontSize: 11,
        color: '#303133',
        fontWeight: 500
      },
      labelLine: {
        show: true,
        length: 20,
        length2: 10
      },
      emphasis: {
        label: {
          show: true,
          fontSize: 13,
          fontWeight: 'bold'
        },
        itemStyle: {
          shadowBlur: 25,
          shadowOffsetX: 0,
          shadowColor: 'rgba(0, 0, 0, 0.3)'
        },
        scale: true,
        scaleSize: 5
      },
      data: categories.map((name, index) => ({
        value: values[index],
        name,
        itemStyle: {
          color: colors[index % colors.length]
        }
      }))
    }]
  })
}

// 获取所有数据
const fetchData = async () => {
  loading.value = true
  try {
    const [
      dashboardRes,
      priceRes,
      rankRes,
      vipRes,
      timeRes,
      featureRes,
      orderStatsRes,
      userStatsRes,
      accountQualityRes
    ] = await Promise.all([
      analyticsAPI.getDashboard(),
      analyticsAPI.getPriceDistribution(),
      analyticsAPI.getRankDistribution(),
      analyticsAPI.getVipDistribution(),
      analyticsAPI.getTimeTrend(),
      analyticsAPI.getPriceVsFeatures(),
      analyticsAPI.getOrderStats(),
      analyticsAPI.getUserStats(),
      analyticsAPI.getAccountQuality()
    ])

    dashboardData.value = dashboardRes
    orderStats.value = orderStatsRes
    userStats.value = userStatsRes
    accountQuality.value = accountQualityRes

    // 渲染所有图表
    renderPriceChart(priceRes)
    renderRankChart(rankRes)
    renderVipChart(vipRes)
    renderTimeChart(timeRes)
    renderFeatureChart(featureRes)
    renderSkinPriceChart(featureRes)
    renderOrderTrendChart(orderStatsRes)
    renderOrderStatusChart(orderStatsRes)
    renderUserTrendChart(userStatsRes)
    // 账号状态分布图表需要dashboard数据，在最后渲染
    renderAccountStatusChart()
    renderSkinDistChart(accountQualityRes)
    renderSecondAuthChart(accountQualityRes)
  } catch (error) {
    ElMessage({
      message: '获取数据失败：' + (error.message || '未知错误'),
      type: 'error'
    })
  } finally {
    loading.value = false
  }
}

// 窗口大小改变时调整图表
const handleResize = () => {
  Object.values(charts).forEach(chart => {
    chart?.resize()
  })
}

onMounted(async () => {
  await initCharts()
  await fetchData()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  Object.values(charts).forEach(chart => {
    chart?.dispose()
  })
})
</script>

<style scoped>
.analytics-view {
  padding: 20px;
  background: #f5f7fa;
  min-height: calc(100vh - 130px);
}

/* 统计卡片样式 */
.stat-card {
  border-radius: 12px;
  border: none;
  transition: all 0.3s ease;
  overflow: hidden;
  position: relative;
}

.stat-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.stat-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, var(--card-color-1), var(--card-color-2));
}

.stat-card-1 {
  --card-color-1: #667eea;
  --card-color-2: #764ba2;
}

.stat-card-2 {
  --card-color-1: #f093fb;
  --card-color-2: #4facfe;
}

.stat-card-3 {
  --card-color-1: #4facfe;
  --card-color-2: #00f2fe;
}

.stat-card-4 {
  --card-color-1: #43e97b;
  --card-color-2: #38f9d7;
}

.stat-card-5 {
  --card-color-1: #fa709a;
  --card-color-2: #fee140;
}

.stat-card-6 {
  --card-color-1: #30cfd0;
  --card-color-2: #330867;
}

.stat-card-7 {
  --card-color-1: #a8edea;
  --card-color-2: #fed6e3;
}

.stat-card-8 {
  --card-color-1: #ff9a9e;
  --card-color-2: #fecfef;
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 8px 0;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, var(--card-color-1), var(--card-color-2));
  color: white;
  flex-shrink: 0;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #303133;
  margin-bottom: 4px;
  line-height: 1.2;
}

.stat-label {
  font-size: 13px;
  color: #909399;
  font-weight: 500;
}

/* 图表卡片样式 */
.chart-card {
  border-radius: 12px;
  border: none;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
  background: #fff;
}

.chart-card:hover {
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.12);
  transform: translateY(-2px);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.card-title .el-icon {
  color: #409eff;
  font-size: 18px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .analytics-view {
    padding: 10px;
  }

  .stat-value {
    font-size: 24px;
  }

  .stat-icon {
    width: 50px;
    height: 50px;
  }
}
</style>

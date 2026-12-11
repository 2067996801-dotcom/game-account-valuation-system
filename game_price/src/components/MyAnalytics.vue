<template>
  <div class="my-analytics" v-loading="loading">
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card>
          <template #header>价格分布</template>
          <div ref="priceChartRef" style="height: 300px"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>段位分布</template>
          <div ref="rankChartRef" style="height: 300px"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card>
          <template #header>贵族等级分布</template>
          <div ref="vipChartRef" style="height: 300px"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>时间趋势</template>
          <div ref="timeChartRef" style="height: 300px"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import * as echarts from 'echarts'
import { ElMessage } from 'element-plus'
import { nextTick, onMounted, onUnmounted, ref } from 'vue'
import { analyticsAPI } from '../api'

const loading = ref(false)
const priceChartRef = ref(null)
const rankChartRef = ref(null)
const vipChartRef = ref(null)
const timeChartRef = ref(null)

let priceChart = null
let rankChart = null
let vipChart = null
let timeChart = null

const initCharts = () => {
  // 价格分布图表
  if (priceChartRef.value) {
    priceChart = echarts.init(priceChartRef.value)
  }

  // 段位分布图表
  if (rankChartRef.value) {
    rankChart = echarts.init(rankChartRef.value)
  }

  // 贵族等级分布图表
  if (vipChartRef.value) {
    vipChart = echarts.init(vipChartRef.value)
  }

  // 时间趋势图表
  if (timeChartRef.value) {
    timeChart = echarts.init(timeChartRef.value)
  }
}

const fetchData = async () => {
  loading.value = true
  // 声明变量在函数作用域内
  let priceRes = null
  let rankRes = null
  let vipRes = null
  let timeRes = null
  
  try {
    const results = await Promise.all([
      analyticsAPI.getPriceDistribution(),
      analyticsAPI.getRankDistribution(),
      analyticsAPI.getVipDistribution(),
      analyticsAPI.getTimeTrend()
    ])
    
    priceRes = results[0]
    rankRes = results[1]
    vipRes = results[2]
    timeRes = results[3]

    // 更新价格分布图表 - 高级设计
    if (priceRes && priceRes.categories && priceRes.categories.length > 0) {
      // 如果图表未初始化，尝试初始化
      if (!priceChart && priceChartRef.value) {
        priceChart = echarts.init(priceChartRef.value)
      }
      
      if (priceChart) {
        priceChart.setOption({
          backgroundColor: 'transparent',
          tooltip: {
            trigger: 'axis',
            axisPointer: { type: 'shadow' },
            backgroundColor: 'rgba(50, 50, 50, 0.9)',
            borderColor: '#409eff',
            borderWidth: 1,
            textStyle: { color: '#fff' },
            formatter: (params) => {
              const data = params[0]
              return `${data.name}<br/>数量: ${data.value}个`
            }
          },
          grid: {
            left: '3%',
            right: '4%',
            bottom: '3%',
            containLabel: true
          },
          xAxis: {
            type: 'category',
            data: priceRes.categories,
            axisLine: { lineStyle: { color: '#e0e0e0' } },
            axisLabel: { color: '#666', rotate: 0 }
          },
          yAxis: {
            type: 'value',
            name: '账号数量',
            nameTextStyle: { color: '#666' },
            axisLine: { lineStyle: { color: '#e0e0e0' } },
            axisLabel: { color: '#666' },
            splitLine: { lineStyle: { color: '#f0f0f0', type: 'dashed' } }
          },
          series: [{
            name: '账号数量',
            data: priceRes.values,
            type: 'bar',
            barWidth: '60%',
            itemStyle: {
              borderRadius: [4, 4, 0, 0],
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: '#667eea' },
                { offset: 0.5, color: '#764ba2' },
                { offset: 1, color: '#764ba2' }
              ])
            },
            emphasis: {
              itemStyle: {
                shadowBlur: 10,
                shadowOffsetX: 0,
                shadowColor: 'rgba(0, 0, 0, 0.5)'
              }
            },
            label: {
              show: true,
              position: 'top',
              color: '#666',
              fontSize: 12
            }
          }]
        })
      }
    }

    // 更新段位分布图表 - 自适应设计
    if (rankRes && rankRes.categories && rankRes.categories.length > 0) {
      // 如果图表未初始化，尝试初始化
      if (!rankChart && rankChartRef.value) {
        rankChart = echarts.init(rankChartRef.value)
      }
      
      if (rankChart) {
        const colors = ['#667eea', '#764ba2', '#f093fb', '#4facfe', '#00f2fe', '#43e97b', '#fa709a', '#fee140', '#30cfd0', '#a8edea', '#fed6e3', '#ffecd2', '#ff9a9e', '#fecfef', '#fecfef', '#fad0c4', '#ffd1ff', '#a1c4fd', '#c2e9fb', '#ffecd2', '#fcb69f']
        
        // 计算总数，用于计算百分比
        const total = rankRes.values.reduce((sum, val) => sum + val, 0)
        
        // 准备数据，计算百分比
        const chartData = rankRes.categories.map((name, index) => {
          const value = rankRes.values[index]
          const percent = total > 0 ? (value / total * 100).toFixed(2) : 0
          return {
            value: value,
            name: name,
            percent: parseFloat(percent),
            itemStyle: {
              color: colors[index % colors.length]
            }
          }
        })
        
        // 根据数据量调整配置
        const dataCount = chartData.length
        const hasManyItems = dataCount > 10
        
        rankChart.setOption({
          backgroundColor: 'transparent',
          tooltip: {
            trigger: 'item',
            backgroundColor: 'rgba(50, 50, 50, 0.9)',
            borderColor: '#409eff',
            borderWidth: 1,
            textStyle: { color: '#fff' },
            formatter: (params) => {
              return `${params.name}<br/>数量: ${params.value}<br/>占比: ${params.percent}%`
            }
          },
          legend: {
            orient: hasManyItems ? 'vertical' : 'horizontal',
            right: hasManyItems ? 10 : 'auto',
            left: hasManyItems ? 'auto' : 'center',
            top: hasManyItems ? 'center' : 'bottom',
            bottom: hasManyItems ? 'auto' : 10,
            type: 'scroll', // 使用滚动图例，避免过多项时溢出
            textStyle: { 
              color: '#666', 
              fontSize: hasManyItems ? 11 : 12,
              width: hasManyItems ? 80 : 'auto',
              overflow: 'truncate',
              ellipsis: '...'
            },
            itemWidth: 12,
            itemHeight: 8,
            itemGap: hasManyItems ? 5 : 10,
            pageButtonItemGap: 5,
            pageButtonPosition: 'end',
            pageFormatter: '{current}/{total}',
            pageIconColor: '#409eff',
            pageIconInactiveColor: '#ccc',
            pageIconSize: 12,
            pageTextStyle: {
              color: '#666'
            }
          },
          series: [{
            type: 'pie',
            radius: hasManyItems ? ['30%', '60%'] : ['40%', '70%'], // 数据多时缩小半径，给图例更多空间
            center: hasManyItems ? ['40%', '50%'] : ['35%', '50%'],
            minAngle: 2, // 最小角度，过滤太小的扇区
            avoidLabelOverlap: true,
            itemStyle: {
              borderRadius: 6,
              borderColor: '#fff',
              borderWidth: 2
            },
            label: {
              show: !hasManyItems, // 数据多时不显示标签，避免重叠
              formatter: (params) => {
                // 只显示占比大于1%的标签
                if (params.percent < 1) {
                  return ''
                }
                return `${params.name}\n${params.percent}%`
              },
              fontSize: 11,
              color: '#333',
              fontWeight: 'normal',
              lineHeight: 16
            },
            labelLine: {
              show: !hasManyItems, // 数据多时不显示标签线
              length: 15,
              length2: 10,
              smooth: 0.2,
              lineStyle: {
                width: 1,
                type: 'solid'
              }
            },
            emphasis: {
              label: {
                show: true,
                fontSize: 13,
                fontWeight: 'bold'
              },
              itemStyle: {
                shadowBlur: 20,
                shadowOffsetX: 0,
                shadowColor: 'rgba(0, 0, 0, 0.5)'
              },
              scale: true,
              scaleSize: 5
            },
            data: chartData
          }]
        })
      }
    }

    // 更新贵族等级分布图表 - 高级设计
    if (vipRes && vipRes.categories && vipRes.categories.length > 0) {
      // 如果图表未初始化，尝试初始化
      if (!vipChart && vipChartRef.value) {
        vipChart = echarts.init(vipChartRef.value)
      }
      
      if (vipChart) {
        const vipColors = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#ffeaa7', '#dda15e', '#bc6c25', '#6c5ce7', '#a29bfe', '#fd79a8', '#fdcb6e']
        vipChart.setOption({
          backgroundColor: 'transparent',
          tooltip: {
            trigger: 'item',
            backgroundColor: 'rgba(50, 50, 50, 0.9)',
            borderColor: '#409eff',
            borderWidth: 1,
            textStyle: { color: '#fff' },
            formatter: '{b}: {c} ({d}%)'
          },
          legend: {
            orient: 'horizontal',
            bottom: 10,
            textStyle: { color: '#666', fontSize: 11 }
          },
          series: [{
            type: 'pie',
            radius: ['45%', '75%'],
            center: ['50%', '45%'],
            avoidLabelOverlap: true,
            itemStyle: {
              borderRadius: 6,
              borderColor: '#fff',
              borderWidth: 2
            },
            label: {
              show: true,
              formatter: '{b}: {d}%',
              fontSize: 11,
              color: '#333'
            },
            labelLine: {
              show: true,
              length: 15,
              length2: 10
            },
            emphasis: {
              label: {
                show: true,
                fontSize: 13,
                fontWeight: 'bold'
              },
              itemStyle: {
                shadowBlur: 20,
                shadowOffsetX: 0,
                shadowColor: 'rgba(0, 0, 0, 0.5)'
              }
            },
            data: vipRes.categories.map((name, index) => ({
              value: vipRes.values[index],
              name,
              itemStyle: {
                color: vipColors[index % vipColors.length]
              }
            }))
          }]
        })
      }
    }

    // 更新时间趋势图表 - 高级设计
    if (timeRes && timeRes.dates && timeRes.dates.length > 0) {
      // 如果图表未初始化，尝试初始化
      if (!timeChart && timeChartRef.value) {
        timeChart = echarts.init(timeChartRef.value)
      }
      
      if (timeChart) {
        timeChart.setOption({
          backgroundColor: 'transparent',
          tooltip: {
            trigger: 'axis',
            backgroundColor: 'rgba(50, 50, 50, 0.9)',
            borderColor: '#409eff',
            borderWidth: 1,
            textStyle: { color: '#fff' },
            axisPointer: {
              type: 'cross',
              label: { backgroundColor: '#409eff' }
            },
            formatter: (params) => {
              const data = params[0]
              return `${data.name}<br/>发布数量: ${data.value}个`
            }
          },
          grid: {
            left: '3%',
            right: '4%',
            bottom: '10%',
            top: '10%',
            containLabel: true
          },
          xAxis: {
            type: 'category',
            boundaryGap: false,
            data: timeRes.dates,
            axisLine: { lineStyle: { color: '#e0e0e0' } },
            axisLabel: { 
              color: '#666', 
              rotate: 45,
              interval: 0,
              formatter: (value) => {
                // 只显示日期部分，不显示时间
                return value.split(' ')[0] || value
              }
            }
          },
          yAxis: {
            type: 'value',
            name: '发布数量',
            nameTextStyle: { color: '#666' },
            axisLine: { lineStyle: { color: '#e0e0e0' } },
            axisLabel: { color: '#666' },
            splitLine: { 
              lineStyle: { 
                color: '#f0f0f0', 
                type: 'dashed' 
              } 
            }
          },
          series: [{
            name: '发布数量',
            data: timeRes.counts || [],
            type: 'line',
            smooth: true,
            symbol: 'circle',
            symbolSize: 6,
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
                shadowBlur: 10,
                shadowOffsetX: 0,
                shadowColor: 'rgba(0, 0, 0, 0.5)'
              }
            }
          }]
        })
        // 确保图表正确渲染
        timeChart.resize()
      }
    } else if (timeRes && (!timeRes.dates || timeRes.dates.length === 0)) {
      // 没有数据时显示提示
      if (!timeChart && timeChartRef.value) {
        timeChart = echarts.init(timeChartRef.value)
      }
      if (timeChart) {
        timeChart.setOption({
          title: {
            text: '暂无数据',
            left: 'center',
            top: 'middle',
            textStyle: {
              color: '#999',
              fontSize: 16
            }
          }
        })
      }
    }
    
    // 所有图表渲染完成后，触发 resize 确保正确显示
    setTimeout(() => {
      priceChart?.resize()
      rankChart?.resize()
      vipChart?.resize()
      timeChart?.resize()
    }, 50)
  } catch (error) {
    ElMessage({
      message: '获取数据失败：' + (error.message || '未知错误'),
      type: 'error'
    })
  } finally {
    loading.value = false
  }
}

// 响应式调整函数
const handleResize = () => {
  priceChart?.resize()
  rankChart?.resize()
  vipChart?.resize()
  timeChart?.resize()
}

// 组件卸载时清理
onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  priceChart?.dispose()
  rankChart?.dispose()
  vipChart?.dispose()
  timeChart?.dispose()
})

onMounted(async () => {
  // 等待 DOM 完全渲染
  await nextTick()
  
  // 延迟初始化，确保容器有尺寸
  setTimeout(() => {
    initCharts()
    
    // 初始化完成后获取数据
    fetchData()
  }, 100)
  
  // 添加窗口大小改变监听
  window.addEventListener('resize', handleResize)
})
</script>

<style scoped>
.my-analytics {
  padding: 20px;
}
</style>

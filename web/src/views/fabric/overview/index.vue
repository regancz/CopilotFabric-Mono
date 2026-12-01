<template>
  <div class="dashboard-container">
    <el-row :gutter="40" class="panel-group">
      <el-col :xs="12" :sm="12" :lg="6" class="card-panel-col">
        <div class="card-panel">
          <div class="card-panel-icon-wrapper icon-people">
            <svg-icon icon-class="customer-group" class-name="card-panel-icon" />
          </div>
          <div class="card-panel-description">
            <div class="card-panel-text">
              Peer Nodes
            </div>
            <div style="text-align: right;">
              <count-to :start-val="0" :end-val="peerNodesCount" :duration="2600" class="card-panel-num" />
            </div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="12" :lg="6" class="card-panel-col">
        <div class="card-panel">
          <div class="card-panel-icon-wrapper icon-message">
            <svg-icon icon-class="customer-group" class-name="card-panel-icon" />
          </div>
          <div class="card-panel-description">
            <div class="card-panel-text">
              Organizations
            </div>
            <div style="text-align: right;">
              <count-to :start-val="0" :end-val="organizations" :duration="3000" class="card-panel-num" />
            </div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="12" :lg="6" class="card-panel-col">
        <div class="card-panel">
          <div class="card-panel-icon-wrapper icon-money">
            <svg-icon icon-class="order" class-name="card-panel-icon" />
          </div>
          <div class="card-panel-description">
            <div class="card-panel-text">
              Orderer Nodes
            </div>
            <div style="text-align: right;">
              <count-to :start-val="0" :end-val="ordererNodesCount" :duration="3200" class="card-panel-num" />
            </div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="12" :lg="6" class="card-panel-col">
        <div class="card-panel">
          <div class="card-panel-icon-wrapper icon-shopping">
            <svg-icon icon-class="ca" class-name="card-panel-icon" />
          </div>
          <div class="card-panel-description">
            <div class="card-panel-text">
              CA Server
            </div>
            <div style="text-align: right;">
              <count-to :start-val="0" :end-val="caCount" :duration="3600" class="card-panel-num" />
            </div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="12" :lg="6" class="card-panel-col">
        <div class="card-panel">
          <div class="card-panel-icon-wrapper icon-people">
            <svg-icon icon-class="channel" class-name="card-panel-icon" />
          </div>
          <div class="card-panel-description">
            <div class="card-panel-text">
              Channel
            </div>
            <div style="text-align: right;">
              <count-to :start-val="0" :end-val="channel" :duration="2600" class="card-panel-num" />
            </div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="12" :lg="6" class="card-panel-col">
        <div class="card-panel">
          <div class="card-panel-icon-wrapper icon-message">
            <svg-icon icon-class="block" class-name="card-panel-icon" />
          </div>
          <div class="card-panel-description">
            <div class="card-panel-text">
              Block Height
            </div>
            <div style="text-align: right;">
              <count-to :start-val="0" :end-val="blockHeight" :duration="3000" class="card-panel-num" />
            </div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="12" :lg="6" class="card-panel-col">
        <div class="card-panel">
          <div class="card-panel-icon-wrapper icon-money">
            <svg-icon icon-class="transaction" class-name="card-panel-icon" />
          </div>
          <div class="card-panel-description">
            <div class="card-panel-text">
              Transaction
            </div>
            <div style="text-align: right;">
              <count-to :start-val="0" :end-val="transactionCount" :duration="3200" class="card-panel-num" />
            </div>
          </div>
        </div>
      </el-col>
      <el-col :xs="12" :sm="12" :lg="6" class="card-panel-col">
        <div class="card-panel">
          <div class="card-panel-icon-wrapper icon-shopping">
            <svg-icon icon-class="chaincode" class-name="card-panel-icon" />
          </div>
          <div class="card-panel-description">
            <div class="card-panel-text">
              Chaincode
            </div>
            <div style="text-align: right;">
              <count-to :start-val="0" :end-val="chaincodeCount" :duration="3600" class="card-panel-num" />
            </div>
          </div>
        </div>
      </el-col>
    </el-row>
    <div class="section">
      <div class="section-title">通道</div>
      <el-divider />
      <el-table
        :data="channelList"
        style="width: 100%"
        :border="false"
        :stripe="true"
        :header-cell-style="{padding: '10px 20px'}"
        :cell-style="{padding: '10px 20px'}"
      >
        <el-table-column
          prop="name"
          label="名称"
          sortable
          width="220"
          :show-overflow-tooltip="true"
        />
        <el-table-column
          prop="domain"
          label="域名"
          sortable
          width="280"
          :show-overflow-tooltip="true"
        />
        <el-table-column
          prop="orgCount"
          label="组织数目"
          sortable
          width="200"
          :show-overflow-tooltip="true"
        />
        <el-table-column
          prop="ordererCount"
          label="Orderer数目"
          sortable
          width="200"
          :show-overflow-tooltip="true"
        />
        <el-table-column
          prop="version"
          label="版本"
          sortable
          width="150"
          :show-overflow-tooltip="true"
        />
        <el-table-column
          prop="createTime"
          label="创建时间"
          sortable
          width="220"
          :show-overflow-tooltip="true"
        />
        <el-table-column
          prop="status"
          label="状态"
          sortable
          width="150"
          :show-overflow-tooltip="true"
        />
        <el-table-column
          prop="remarks"
          label="备注"
          width="200"
          :formatter="formatter"
          :show-overflow-tooltip="true"
        />
      </el-table>
    </div>

    <div class="section">
      <div class="section-title">组织</div>
      <el-divider />
      <el-table
        :data="orgList"
        style="width: 100%"
        :border="false"
        :stripe="true"
        :header-cell-style="{padding: '10px 20px'}"
        :cell-style="{padding: '10px 20px'}"
      >
        <el-table-column
          prop="name"
          label="名称"
          sortable
          width="220"
          :show-overflow-tooltip="true"
        />
        <el-table-column
          prop="domain"
          label="域名"
          sortable
          width="280"
          :show-overflow-tooltip="true"
        />
        <el-table-column
          prop="peerCount"
          label="Peer数目"
          sortable
          width="220"
          :show-overflow-tooltip="true"
        />
        <el-table-column
          prop="version"
          label="版本"
          sortable
          width="250"
          :show-overflow-tooltip="true"
        />
        <el-table-column
          prop="status"
          label="状态"
          sortable
          width="250"
          :show-overflow-tooltip="true"
        />
        <el-table-column
          prop="remarks"
          label="备注"
          width="200"
          :formatter="formatter"
          :show-overflow-tooltip="true"
        />
      </el-table>
    </div>
    <div class="section">
      <div class="section-title">链码</div>
      <el-divider />
      <el-table
        :data="chaincodeList"
        style="width: 100%"
        :border="false"
        :stripe="true"
        :header-cell-style="{padding: '10px 20px'}"
        :cell-style="{padding: '10px 20px'}"
      >
        <el-table-column
          prop="name"
          label="名称"
          sortable
          width="220"
          :show-overflow-tooltip="true"
        />
        <el-table-column
          prop="domain"
          label="域名"
          sortable
          width="280"
          :show-overflow-tooltip="true"
        />
        <el-table-column
          prop="version"
          label="版本"
          sortable
          width="250"
          :show-overflow-tooltip="true"
        />
        <el-table-column
          prop="status"
          label="状态"
          sortable
          width="250"
          :show-overflow-tooltip="true"
        />
        <el-table-column
          prop="remarks"
          label="备注"
          width="200"
          :show-overflow-tooltip="true"
        />
      </el-table>
    </div>
  </div>
</template>

<script>
import CountTo from 'vue-count-to'
import { getBlockHeight, getCACount, getChaincodeCount, getChannel, getOrdererNodesCount, getOrganizations, getPeerNodesCount, getTransactionCount } from '@/api/dashboard'
import { Message } from 'element-ui'
import { queryAllChaincode, queryAllChannel, queryAllOrg } from '@/api/overview'

export default {
  components: {
    CountTo
  },
  data() {
    return {
      blockHeight: 0,
      caCount: 0,
      chaincodeCount: 0,
      channel: 0,
      ordererNodesCount: 0,
      organizations: 0,
      peerNodesCount: 0,
      transactionCount: 0,
      channelList: [],
      orgList: [],
      chaincodeList: []
    }
  },
  mounted() {
    this.fetchDataAndUpdate()
    this.queryChannelData()
    this.queryOrgData()
    this.queryChaincodeData()
  },
  methods: {
    fetchDataAndUpdate() {
    // 封装所有异步请求
      const requests = [
        getBlockHeight(),
        getCACount(),
        getChaincodeCount(),
        getChannel(),
        getOrdererNodesCount(),
        getOrganizations(),
        getPeerNodesCount(),
        getTransactionCount()
      ]

      // 执行所有请求并处理响应
      Promise.all(requests.map(request => request.catch(error => ({ error }))))
        .then(responses => {
        // 处理每个请求的响应
          this.blockHeight = this.extractData(responses[0])
          this.caCount = this.extractData(responses[1])
          this.chaincodeCount = this.extractData(responses[2])
          this.channel = this.extractData(responses[3])
          this.ordererNodesCount = this.extractData(responses[4])
          this.organizations = this.extractData(responses[5])
          this.peerNodesCount = this.extractData(responses[6])
          this.transactionCount = this.extractData(responses[7])
        })
        .catch(error => {
          console.error(error) // 打印详细错误信息
          console.log('err' + error) // for debug
          Message({
            message: error.message,
            type: 'error',
            duration: 5 * 1000
          })
          return Promise.reject(error)
        })
    },
    extractData(response) {
      return response && !response.error ? response.data.count : undefined
    },
    handleSetLineChartData(type) {
      this.$emit('handleSetLineChartData', type)
    },
    async queryChannelData() {
      try {
        // Call your API to query channel data
        const response = await queryAllChannel()
        this.channelList = response.data // Assign the queried data to channelList
      } catch (error) {
        console.error('Error querying channel data:', error)
      }
    },
    async queryOrgData() {
      try {
        // Call your API to query org data
        const response = await queryAllOrg()
        this.orgList = response.data // Assign the queried data to orgList
      } catch (error) {
        console.error('Error querying org data:', error)
      }
    },
    async queryChaincodeData() {
      try {
        // Call your API to query chaincode data
        const response = await queryAllChaincode()
        this.chaincodeList = response.data // Assign the queried data to chaincodeList
      } catch (error) {
        console.error('Error querying chaincode data:', error)
      }
    }
  }
}
</script>

<style lang="scss" scoped>

.dashboard-container {
  margin: 20px;
}

.section {
  flex: 1;
  overflow: auto;
}

.section-title {
  font-size: 24px;
  font-weight: bold;
  margin-bottom: 10px;
}

.consortium-container {
  margin: 20px;
}

.consortium-title {
  font-size: 24px;
  font-weight: bold;
  margin-bottom: 10px;
}

.separator {
  margin: 10px 0;
  border: 1px solid #ccc;
}

.consortium-list {
  display: flex;
  flex-wrap: wrap;
}

.consortium-item {
  width: 100%;
  padding: 10px;
  border: 1px solid #ccc;
  border-radius: 8px;
  margin: 10px 0;
  box-sizing: border-box;
}

.consortium-info {
  display: flex;
  align-items: center;
  margin-bottom: 5px;
}

.info-label {
  font-weight: bold;
  margin-right: 5px;
}

.info-value {
  flex-grow: 1;
}

.el-table {
  margin-bottom: 20px;
}
.panel-group {
  margin-top: 18px;
  padding: 0 10px;

  .card-panel-col {
    margin-bottom: 32px;
  }

  .card-panel {
    height: 98px;
    cursor: pointer;
    font-size: 8px;
    position: relative;
    overflow: hidden;
    color: #666;
    background: #fff;
    box-shadow: 4px 4px 40px rgba(0, 0, 0, .05);
    border-color: rgba(0, 0, 0, .05);

    &:hover {
      .card-panel-icon-wrapper {
        color: #fff;
      }

      .icon-people {
        background: #40c9c6;
      }

      .icon-message {
        background: #36a3f7;
      }

      .icon-money {
        background: #f4516c;
      }

      .icon-shopping {
        background: #34bfa3
      }
    }

    .icon-people {
      color: #40c9c6;
    }

    .icon-message {
      color: #36a3f7;
    }

    .icon-money {
      color: #f4516c;
    }

    .icon-shopping {
      color: #34bfa3
    }

    .card-panel-icon-wrapper {
      float: left;
      margin: 14px 0 0 14px;
      padding: 16px;
      transition: all 0.38s ease-out;
      border-radius: 6px;
    }

    .card-panel-icon {
      float: left;
      font-size: 48px;
    }

    .card-panel-description {
      float: right;
      font-weight: bold;
      margin: 26px;
      margin-left: 0px;

      .card-panel-text {
        line-height: 18px;
        color: rgba(0, 0, 0, 0.45);
        font-size: 16px;
        margin-bottom: 12px;
      }

      .card-panel-num {
        font-size: 20px;
      }
    }
  }
}

@media (max-width:550px) {
  .card-panel-description {
    display: none;
  }

  .card-panel-icon-wrapper {
    float: none !important;
    width: 100%;
    height: 100%;
    margin: 0 !important;

    .svg-icon {
      display: block;
      margin: 14px auto !important;
      float: none !important;
    }
  }
}
</style>

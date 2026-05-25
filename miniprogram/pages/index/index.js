// pages/index/index.js
const app = getApp();
const request = require('../../utils/request');
const { getCrop, getStage, getStageEmoji, getRemainTime, STAGE_NAMES } = require('../../utils/crops');

Page({
  data: {
    userInfo: null,
    farmData: null,
    plots: [],         // 土地数组
    level: 1,
    exp: 0,
    expMax: 100,
    coins: 1000,
    loading: true,
    showPlantModal: false, // 种植弹窗
    selectedPlot: null,     // 选中的土地索引
    cropList: [],           // 可种植作物列表
    floatTexts: [],         // 飘字动画
  },

  onLoad() {
    this.loadFarmData();
  },

  onShow() {
    // 每次显示刷新数据
    this.loadFarmData();
  },

  onPullDownRefresh() {
    this.loadFarmData().then(() => {
      wx.stopPullDownRefresh();
    });
  },

  async loadFarmData() {
    this.setData({ loading: true });
    try {
      // 并行请求农场数据和用户信息
      const [farmRes, userRes] = await Promise.all([
        request.get('/farm/my-farm'),
        request.get('/auth/me')
      ]);

      const farm = farmRes;
      const user = userRes;

      // 处理土地数据
      const plots = (farm.plots || []).map((plot, index) => {
        let stageInfo = null;
        if (plot.crop_id) {
          const cropDef = getCrop(plot.crop_id);
          const stage = getStage(cropDef.grow_time, plot.elapsed_seconds || 0);
          const emoji = getStageEmoji(cropDef, stage);
          const stageName = STAGE_NAMES[stage];
          const remainTime = stage < 3 ? getRemainTime(cropDef.grow_time, plot.elapsed_seconds || 0) : '';
          const healthPercent = Math.max(0, Math.min(100, (plot.health || 100)));
          const progress = Math.min(100, ((plot.elapsed_seconds || 0) / cropDef.grow_time) * 100);
          stageInfo = { stage, emoji, stageName, remainTime, healthPercent, progress, cropDef };
        }
        return {
          index,
          plot_id: plot.id,
          crop_id: plot.crop_id,
          is_locked: plot.is_locked || false,
          is_empty: !plot.crop_id,
          is_ready: stageInfo && stageInfo.stage === 3,
          stageInfo,
        };
      });

      this.setData({
        farmData: farm,
        plots,
        userInfo: user,
        level: user.level,
        exp: user.experience,
        coins: user.coins,
        loading: false,
      });
    } catch (err) {
      console.error('加载农场失败:', err);
      this.setData({ loading: false });
      wx.showToast({ title: '加载失败', icon: 'none' });
    }
  },

  // 点击土地
  onPlotTap(e) {
    const { index } = e.currentTarget.dataset;
    const plot = this.data.plots[index];

    if (plot.is_locked) {
      wx.showToast({ title: '土地未解锁', icon: 'none' });
      return;
    }

    if (plot.is_empty) {
      // 空地 → 弹出种植选择
      this.showPlantModal(index);
    } else if (plot.is_ready) {
      // 成熟 → 收获
      this.harvestCrop(index);
    } else {
      // 生长中 → 显示信息
      this.showPlotInfo(plot);
    }
  },

  // 长按土地 → 除草/杀虫
  onPlotLongPress(e) {
    const { index } = e.currentTarget.dataset;
    const plot = this.data.plots[index];
    if (plot.is_empty || plot.is_locked) return;

    wx.showActionSheet({
      itemList: ['🧹 除草 (+15%健康)', '🐛 杀虫 (+15%健康)', '🔍 查看详情'],
      success: async (res) => {
        if (res.tapIndex === 0) await this.maintainPlot(index, 'weed');
        else if (res.tapIndex === 1) await this.maintainPlot(index, 'insect');
        else if (res.tapIndex === 2) this.showPlotInfo(plot);
      }
    });
  },

  // 显示种植弹窗
  showPlantModal(plotIndex) {
    const { getCropList } = require('../../utils/crops');
    const cropList = getCropList(this.data.level);
    this.setData({
      showPlantModal: true,
      selectedPlot: plotIndex,
      cropList,
    });
  },

  // 关闭种植弹窗
  closePlantModal() {
    this.setData({ showPlantModal: false, selectedPlot: null });
  },

  // 选择作物种植
  async onPlantCrop(e) {
    const { cropid } = e.currentTarget.dataset;
    const crop = getCrop(cropid);
    const plotIndex = this.data.selectedPlot;

    if (this.data.coins < crop.seed_price) {
      wx.showToast({ title: '金币不足', icon: 'none' });
      return;
    }

    wx.showLoading({ title: '种植中...' });
    try {
      await request.post('/farm/plant', {
        plot_id: this.data.plots[plotIndex].plot_id,
        crop_id: cropid,
      });

      this.closePlantModal();
      wx.hideLoading();
      wx.showToast({ title: `种下${crop.name}!`, icon: 'success' });
      this.loadFarmData();
    } catch (err) {
      wx.hideLoading();
    }
  },

  // 收获作物
  async harvestCrop(plotIndex) {
    const plot = this.data.plots[plotIndex];
    const cropDef = plot.stageInfo.cropDef;

    wx.showLoading({ title: '收获中...' });
    try {
      const res = await request.post('/farm/harvest', {
        plot_id: plot.plot_id,
      });

      wx.hideLoading();

      // 显示飘字
      const earnings = res.earnings || cropDef.sell_price;
      this.showFloatText(`+${earnings} 🪙`);

      wx.showToast({ title: `收获${cropDef.name}!`, icon: 'success' });
      this.loadFarmData();
    } catch (err) {
      wx.hideLoading();
    }
  },

  // 维护土地（除草/杀虫）
  async maintainPlot(plotIndex, action) {
    try {
      await request.post(`/farm/${action}`, {
        plot_id: this.data.plots[plotIndex].plot_id,
      });
      wx.showToast({ title: action === 'weed' ? '除草完成!' : '杀虫完成!', icon: 'success' });
      this.loadFarmData();
    } catch (err) { /* handled by request util */ }
  },

  // 显示土地详情
  showPlotInfo(plot) {
    const info = plot.stageInfo;
    if (!info) return;
    wx.showModal({
      title: info.cropDef.name,
      content: `阶段: ${info.stageName}\n剩余: ${info.remainTime}\n健康: ${info.healthPercent}%\n售价: ${info.cropDef.sell_price} 🪙`,
      showCancel: false,
      confirmText: '知道了'
    });
  },

  // 飘字动画
  showFloatText(text) {
    const id = Date.now();
    const floatTexts = [...this.data.floatTexts, { id, text }];
    this.setData({ floatTexts });
    setTimeout(() => {
      const floatTexts = this.data.floatTexts.filter(t => t.id !== id);
      this.setData({ floatTexts });
    }, 1500);
  },

  // 一键收获所有成熟作物
  async harvestAll() {
    const readyPlots = this.data.plots.filter(p => p.is_ready);
    if (readyPlots.length === 0) {
      wx.showToast({ title: '没有成熟作物', icon: 'none' });
      return;
    }

    wx.showLoading({ title: '一键收获中...' });
    let totalEarnings = 0;
    for (const plot of readyPlots) {
      try {
        const res = await request.post('/farm/harvest', { plot_id: plot.plot_id });
        totalEarnings += (res.earnings || plot.stageInfo.cropDef.sell_price);
      } catch (err) { /* skip */ }
    }
    wx.hideLoading();
    this.showFloatText(`+${totalEarnings} 🪙`);
    wx.showToast({ title: `收获${readyPlots.length}块!`, icon: 'success' });
    this.loadFarmData();
  },
});

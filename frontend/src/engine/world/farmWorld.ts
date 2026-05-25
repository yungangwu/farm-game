// ==================== Farm World Model ====================

import { FarmPlot, TileType, GrowthStage, GridCell } from '../../types';
import { getCrop } from './crops';

const GRID_COLS = 12;
const GRID_ROWS = 12;

export class FarmWorld {
  plots: FarmPlot[][] = [];
  cols: number;
  rows: number;

  constructor(cols = GRID_COLS, rows = GRID_ROWS) {
    this.cols = cols;
    this.rows = rows;
    this.initPlots();
  }

  private initPlots(): void {
    this.plots = [];
    for (let r = 0; r < this.rows; r++) {
      this.plots[r] = [];
      for (let c = 0; c < this.cols; c++) {
        this.plots[r][c] = {
          col: c,
          row: r,
          tileType: TileType.Grass,
          cropType: null,
          growthStage: GrowthStage.Empty,
          health: 100,
          lastWatered: null,
          plantedAt: null,
        };
      }
    }
  }

  getPlot(col: number, row: number): FarmPlot | null {
    if (col < 0 || col >= this.cols || row < 0 || row >= this.rows) return null;
    return this.plots[row][col];
  }

  /** Hoe a grass tile into soil */
  hoe(cell: GridCell): boolean {
    const plot = this.getPlot(cell.col, cell.row);
    if (!plot || plot.tileType !== TileType.Grass || plot.cropType) return false;
    plot.tileType = TileType.Soil;
    return true;
  }

  /** Plant a crop seed on tilled soil */
  plant(cell: GridCell, cropId: string): boolean {
    const plot = this.getPlot(cell.col, cell.row);
    if (!plot || plot.tileType !== TileType.Soil || plot.cropType) return false;
    const crop = getCrop(cropId);
    if (!crop) return false;
    plot.cropType = cropId;
    plot.growthStage = GrowthStage.Seed;
    plot.plantedAt = Date.now();
    plot.health = 100;
    return true;
  }

  /** Water a plot */
  water(cell: GridCell): boolean {
    const plot = this.getPlot(cell.col, cell.row);
    if (!plot) return false;
    plot.tileType = TileType.Watered;
    plot.lastWatered = Date.now();
    return true;
  }

  /** Harvest a mature crop */
  harvest(cell: GridCell): { cropId: string; name: string } | null {
    const plot = this.getPlot(cell.col, cell.row);
    if (!plot || plot.growthStage !== GrowthStage.Mature || !plot.cropType) return null;
    const crop = getCrop(plot.cropType);
    if (!crop) return null;

    const result = { cropId: plot.cropType, name: crop.name };
    plot.cropType = null;
    plot.growthStage = GrowthStage.Empty;
    plot.tileType = TileType.Soil;
    plot.plantedAt = null;
    return result;
  }

  /** Update growth based on time elapsed */
  update(dt: number): void {
    const now = Date.now();
    for (let r = 0; r < this.rows; r++) {
      for (let c = 0; c < this.cols; c++) {
        const plot = this.plots[r][c];
        if (!plot.cropType || plot.growthStage === GrowthStage.Mature) continue;

        const crop = getCrop(plot.cropType);
        if (!crop || !plot.plantedAt) continue;

        // Only grows if watered (or was watered recently)
        const isWatered = plot.tileType === TileType.Watered;
        if (!isWatered) continue;

        const elapsed = now - (plot.plantedAt || 0);
        // Total grow time = 4 stages * growTime each
        const totalGrowTime = crop.growTime * 4;
        const progress = Math.min(elapsed / totalGrowTime, 1);

        if (progress >= 1) {
          plot.growthStage = GrowthStage.Mature;
        } else if (progress >= 0.6) {
          plot.growthStage = GrowthStage.Growing;
        } else if (progress >= 0.25) {
          plot.growthStage = GrowthStage.Sprout;
        } else {
          plot.growthStage = GrowthStage.Seed;
        }

        // Water dries out over time (simulate: after 30s revert to soil)
        if (plot.lastWatered && now - plot.lastWatered > 30000) {
          plot.tileType = TileType.Soil;
        }
      }
    }
  }
}

import type { BlockData, BlockMeta } from '../../api/types';

import { ChartBlock } from './renderers/chart/ChartBlock';
import { ComboChartBlock } from './renderers/chart/ComboChartBlock';

import { KLineBlock } from './renderers/kline/KLineBlock';
import { KLineThreeBlock } from './renderers/kline/KLineThreeBlock';
import { EventKLineBlock } from './renderers/kline/EventKLineBlock';

import { TableBlock } from './renderers/table/TableBlock';

import { ContentBlock } from './renderers/text/ContentBlock';
import { NewsBlock } from './renderers/text/NewsBlock';
import { StockNoteBlock } from './renderers/text/StockNoteBlock';
import { CompanyInfoBlock } from './renderers/text/CompanyInfoBlock';

import { ScoreBlock } from './renderers/metric/ScoreBlock';
import { ChipBlock } from './renderers/metric/ChipBlock';
import { SelectionBlock } from './renderers/metric/SelectionBlock';
import { StockComparisonBlock } from './renderers/metric/StockComparisonBlock';
import { RadarSelectionBlock } from './renderers/metric/RadarSelectionBlock';

import { RawPayloadDebug } from './renderers/_debug/RawPayloadDebug';

interface Props {
  block: BlockMeta;
  data: BlockData;
}

export function BlockRenderer({ block, data }: Props) {
  const type = data.type ?? block.type ?? '';

  switch (type) {
    case 'chart':
      return <ChartBlock data={data} />;
    case 'kLine':
      return <KLineBlock data={data} />;
    case 'klineThree':
      return <KLineThreeBlock data={data} />;
    case 'eventLabelKLine':
      return <EventKLineBlock data={data} />;
    case 'dataTable':
    case 'table':
      return <TableBlock data={data} />;
    case 'industryEventLabel':
    case 'filterTable2':
      return <TableBlock data={data} withFilter />;
    case 'content':
      return <ContentBlock data={data} />;
    case 'score':
      return <ScoreBlock data={data} />;
    case 'news':
      return <NewsBlock data={data} />;
    case 'chip':
      return <ChipBlock data={data} />;
    case 'selection':
      return <SelectionBlock data={data} />;
    case 'companyInfo':
      return <CompanyInfoBlock data={data} />;
    case 'stockNote':
      return <StockNoteBlock data={data} />;
    case 'comboChart':
      return <ComboChartBlock data={data} />;
    case 'stockComparison':
      return <StockComparisonBlock data={data} />;
    case 'radarSelection':
      return <RadarSelectionBlock data={data} />;
    case 'calculator':
    default:
      return <RawPayloadDebug data={data} />;
  }
}

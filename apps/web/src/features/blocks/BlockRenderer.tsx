import type { BlockData, BlockMeta } from '../../api/types';
import { ChartBlock } from './renderers/ChartBlock';
import { KLineBlock } from './renderers/KLineBlock';
import { KLineThreeBlock } from './renderers/KLineThreeBlock';
import { EventKLineBlock } from './renderers/EventKLineBlock';
import { TableBlock } from './renderers/TableBlock';
import { ContentBlock } from './renderers/ContentBlock';
import { ScoreBlock } from './renderers/ScoreBlock';
import { NewsBlock } from './renderers/NewsBlock';
import { ChipBlock } from './renderers/ChipBlock';
import { StockNoteBlock } from './renderers/StockNoteBlock';
import { CompanyInfoBlock } from './renderers/CompanyInfoBlock';
import { SelectionBlock } from './renderers/SelectionBlock';
import { ComboChartBlock } from './renderers/ComboChartBlock';
import { StockComparisonBlock } from './renderers/StockComparisonBlock';
import { RadarSelectionBlock } from './renderers/RadarSelectionBlock';
import { RawPayloadDebug } from './renderers/RawPayloadDebug';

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

import { useQuery } from '@tanstack/react-query';
import { api } from './client';

export const useTabs = () =>
  useQuery({
    queryKey: ['tabs'],
    queryFn: api.listTabs,
    staleTime: 24 * 60 * 60 * 1000, // tabs change rarely
  });

export const useTab = (slug: string | undefined) =>
  useQuery({
    queryKey: ['tab', slug],
    queryFn: () => api.getTab(slug!),
    enabled: !!slug,
    staleTime: 24 * 60 * 60 * 1000,
  });

export const useBlockData = (tabIndex: number, blockIdx: number, stockId: string, enabled = true) =>
  useQuery({
    queryKey: ['block', tabIndex, blockIdx, stockId],
    queryFn: () => api.getBlockData(tabIndex, blockIdx, stockId),
    enabled,
    staleTime: 30 * 60 * 1000,
  });

import { useQuery } from "@tanstack/react-query";
import { WorkflowKeys } from "./queryKeys";
import { getSummaryKpis } from "../services/workflows.api";

export const useSummaryKpis = () =>
    useQuery({
        queryKey: WorkflowKeys.summary(),
        queryFn: ({ signal }) => getSummaryKpis({ signal }),
    });
 
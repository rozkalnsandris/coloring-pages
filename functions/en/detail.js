import { handleDetailRequest } from "../_detail-guard.js";

export async function onRequest(context) {
  return handleDetailRequest(context, "en");
}

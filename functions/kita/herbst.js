import { handleKitaPackageRequest } from "../_kita-package.js";

export async function onRequest(context) {
  return handleKitaPackageRequest(context);
}

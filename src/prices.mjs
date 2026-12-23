export const product = "68e6e8a5-1077-49ed-90ed-eb9c5ef29802";
export const gateway = "https://store.czyt.eu.org/api/products/" + product;
export function plans(data) {
  if (data.mode !== "production" || !Array.isArray(data.items))
    throw Error("Store unavailable");
  return data.items
    .filter(
      ({ sku }) =>
        sku.enabled &&
        sku.product === product &&
        [2, 3].includes(sku.tier) &&
        Number.isSafeInteger(sku.days) &&
        sku.days > 0,
    )
    .map(({ sku, total, renewTotal }) => {
      const money = (n) => {
        if (!Number.isSafeInteger(n) || n < 0) throw Error("Invalid price");
        return (
          "¥" + (n / 100).toLocaleString("en-US", { maximumFractionDigits: 2 })
        );
      };
      return {
        tier: sku.tier,
        days: sku.days,
        price: money(total),
        renew: renewTotal == null ? "" : money(renewTotal),
      };
    });
}

import TopShotMarketV3 from 0xc1e4f4f4c4257510
access(all) fun main(addr: Address): {UInt64: UFix64} {
  let out: {UInt64: UFix64} = {}
  if let sale = getAccount(addr).capabilities.borrow<&TopShotMarketV3.SaleCollection>(/public/topshotSalev3Collection) {
    for id in sale.getIDs() { if let p = sale.getPrice(tokenID: id) { out[id] = p } }
  }
  return out
}
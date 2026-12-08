package justfatlard.beets_bears.gametest;

import justfatlard.beets_bears.Bears;
import justfatlard.pandorical.gametest.CreativePlacing;
import justfatlard.pandorical.gametest.Smoke;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Items;

/**
 * The bear eggs sit among vanilla's wild animals in Spawn Eggs, which that group keeps
 * alphabetical: after the bee, before the fox.
 */
public final class CreativeTabPlacing implements FabricClientGameTest {
	private static final String MOD_ID = "beets-bears-justfatlard";

	@Override
	public void runTest(ClientGameTestContext context) {
		Smoke.run(context, MOD_ID, session -> CreativePlacing.check(session, MOD_ID)
			.after(CreativeModeTabs.SPAWN_EGGS, Items.BEE_SPAWN_EGG, Bears.BLACK_BEAR_SPAWN_EGG, Bears.BROWN_BEAR_SPAWN_EGG)
			.verify());
		System.out.println("[beets-bears test] PASSED CreativeTabPlacing");
	}
}

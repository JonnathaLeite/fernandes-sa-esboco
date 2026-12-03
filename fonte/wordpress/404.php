<?php
/**
 * Página não encontrada.
 *
 * @package FernandesSa
 */

get_header();
?>
<main id="conteudo">
	{{ capa }}
	<div class="wrap section">
		<p><a class="button" href="<?php echo esc_url( home_url( '/' ) ); ?>">Voltar para a página inicial</a></p>
	</div>
</main>
<?php
get_footer();
